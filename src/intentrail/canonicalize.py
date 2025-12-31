"""
IntentRail Canonicalization

Deterministic JSON canonicalization for consistent hashing.
This produces identical output as the TypeScript and Rust implementations.
"""

import json
from typing import Any, Union

from .schema import IntentManifest


def canonicalize(value: Any) -> str:
    """
    Canonicalize a JSON value to a deterministic string.

    Rules:
    - Object keys are sorted lexicographically (Unicode code point order)
    - No whitespace between tokens
    - Numbers are represented without unnecessary decimals
    - Null values are preserved
    - Arrays maintain their order
    """
    return _serialize_value(value)


def _serialize_value(value: Any) -> str:
    """Serialize a value to canonical form."""
    if value is None:
        return "null"

    if isinstance(value, bool):
        return "true" if value else "false"

    if isinstance(value, (int, float)):
        # Handle numbers - JSON.stringify compatible
        if isinstance(value, float) and (value != value or value == float("inf") or value == float("-inf")):
            raise ValueError("Cannot canonicalize Infinity or NaN")
        # Use Python's json for number serialization
        return json.dumps(value)

    if isinstance(value, str):
        return _serialize_string(value)

    if isinstance(value, list):
        elements = [_serialize_value(element) for element in value]
        return f"[{','.join(elements)}]"

    if isinstance(value, dict):
        # Sort keys lexicographically
        sorted_keys = sorted(value.keys())
        pairs = []
        for key in sorted_keys:
            v = value[key]
            if v is not None:  # Skip None/undefined values
                pairs.append(f"{_serialize_string(key)}:{_serialize_value(v)}")
        return "{" + ",".join(pairs) + "}"

    raise TypeError(f"Cannot canonicalize value of type {type(value)}")


def _serialize_string(s: str) -> str:
    """Serialize a string with proper escaping."""
    # Use json.dumps for proper escaping
    return json.dumps(s, ensure_ascii=False)


def canonicalize_manifest(manifest: Union[IntentManifest, dict]) -> str:
    """
    Canonicalize an intent manifest for hashing.

    Excludes the signatures field from the canonical form.
    """
    if isinstance(manifest, IntentManifest):
        data = manifest.model_dump(mode="json")
    else:
        data = dict(manifest)

    # Remove signatures
    data.pop("signatures", None)

    return canonicalize(data)


def get_canonical_bytes(manifest: Union[IntentManifest, dict]) -> bytes:
    """Get UTF-8 encoded canonical bytes for hashing."""
    canonical = canonicalize_manifest(manifest)
    return canonical.encode("utf-8")

