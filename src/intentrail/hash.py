"""
IntentRail Hashing

SHA-256 hashing for intent manifests.
"""

import hashlib
from typing import Union

from .canonicalize import get_canonical_bytes
from .schema import IntentManifest


def hash_bytes(data: bytes) -> bytes:
    """Compute SHA-256 hash of bytes."""
    return hashlib.sha256(data).digest()


def hash_manifest(manifest: Union[IntentManifest, dict]) -> bytes:
    """
    Compute SHA-256 hash of intent manifest.

    Returns the raw 32-byte hash.
    """
    canonical_bytes = get_canonical_bytes(manifest)
    return hash_bytes(canonical_bytes)


def hash_manifest_hex(manifest: Union[IntentManifest, dict]) -> str:
    """Compute SHA-256 hash of intent manifest as hex string."""
    return bytes_to_hex(hash_manifest(manifest))


def bytes_to_hex(data: bytes) -> str:
    """Convert bytes to hex string."""
    return data.hex()


def hex_to_bytes(hex_str: str) -> bytes:
    """Convert hex string to bytes."""
    return bytes.fromhex(hex_str)

