"""
IntentRail CLI

Command-line interface for intent validation and hashing.
"""

import argparse
import json
import sys
from pathlib import Path

from .schema import IntentManifest
from .hash import hash_manifest_hex
from .canonicalize import canonicalize_manifest
from .verify import verify_intent, VerifyOptions


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="intentrail",
        description="IntentRail CLI - Validate and hash intent manifests",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Validate command
    validate_parser = subparsers.add_parser(
        "validate", help="Validate an intent manifest"
    )
    validate_parser.add_argument("file", type=Path, help="Path to intent JSON file")
    validate_parser.add_argument(
        "--skip-expiry", action="store_true", help="Skip expiration check"
    )
    validate_parser.add_argument(
        "--skip-signatures", action="store_true", help="Skip signature verification"
    )

    # Hash command
    hash_parser = subparsers.add_parser("hash", help="Hash an intent manifest")
    hash_parser.add_argument("file", type=Path, help="Path to intent JSON file")

    # Canonicalize command
    canon_parser = subparsers.add_parser(
        "canonicalize", help="Output canonical form of intent"
    )
    canon_parser.add_argument("file", type=Path, help="Path to intent JSON file")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == "validate":
            validate_command(args)
        elif args.command == "hash":
            hash_command(args)
        elif args.command == "canonicalize":
            canonicalize_command(args)
    except FileNotFoundError:
        print(f"Error: File not found: {args.file}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def validate_command(args):
    """Validate an intent manifest."""
    with open(args.file) as f:
        data = json.load(f)

    try:
        manifest = IntentManifest(**data)
    except Exception as e:
        print(f"❌ Schema validation failed: {e}")
        sys.exit(1)

    options = VerifyOptions(
        skip_expiry=args.skip_expiry,
        skip_signatures=args.skip_signatures,
    )

    result = verify_intent(manifest, options)

    if result.ok:
        print("✅ Intent is valid")
        print(f"   ID: {manifest.intent_id}")
        print(f"   Action: {manifest.action}")
        print(f"   Network: {manifest.network}")
        print(f"   Expires: {manifest.expires_at}")
    else:
        print("❌ Validation failed:")
        for error in result.errors:
            print(f"   - [{error.code}] {error.message}")
        sys.exit(1)


def hash_command(args):
    """Hash an intent manifest."""
    with open(args.file) as f:
        data = json.load(f)

    manifest = IntentManifest(**data)
    hash_hex = hash_manifest_hex(manifest)
    print(hash_hex)


def canonicalize_command(args):
    """Output canonical form of intent."""
    with open(args.file) as f:
        data = json.load(f)

    manifest = IntentManifest(**data)
    canonical = canonicalize_manifest(manifest)
    print(canonical)


if __name__ == "__main__":
    main()

