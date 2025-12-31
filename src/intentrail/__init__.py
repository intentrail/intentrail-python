"""
IntentRail Python SDK

Python SDK for creating, validating, and verifying IntentRail manifests.
"""

from .schema import (
    IntentManifest,
    CreateIntentInput,
    TokenAmount,
    Actor,
    Constraints,
    RequiredAccount,
    TokenAccountPrecondition,
    SlotRange,
    Preconditions,
    ExecutionHints,
    DappInfo,
    Metadata,
    IntentSignature,
    Network,
    ActionType,
)
from .canonicalize import canonicalize, canonicalize_manifest, get_canonical_bytes
from .hash import hash_manifest, hash_bytes, bytes_to_hex, hex_to_bytes
from .verify import verify_intent, verify_signature, VerifyOptions, VerificationResult
from .errors import (
    IntentRailError,
    IntentExpiredError,
    InvalidSignatureError,
    ConstraintViolationError,
    PreconditionsFailedError,
    NetworkMismatchError,
    UnsupportedVersionError,
    SerializationError,
    ValidationError,
)
from .constants import (
    INTENT_VERSION,
    SUPPORTED_VERSIONS,
    SOL_MINT,
    SYSTEM_PROGRAM_ID,
    TOKEN_PROGRAM_ID,
)

__version__ = "0.1.0"

__all__ = [
    # Schema
    "IntentManifest",
    "CreateIntentInput",
    "TokenAmount",
    "Actor",
    "Constraints",
    "RequiredAccount",
    "TokenAccountPrecondition",
    "SlotRange",
    "Preconditions",
    "ExecutionHints",
    "DappInfo",
    "Metadata",
    "IntentSignature",
    "Network",
    "ActionType",
    # Canonicalization
    "canonicalize",
    "canonicalize_manifest",
    "get_canonical_bytes",
    # Hash
    "hash_manifest",
    "hash_bytes",
    "bytes_to_hex",
    "hex_to_bytes",
    # Verify
    "verify_intent",
    "verify_signature",
    "VerifyOptions",
    "VerificationResult",
    # Errors
    "IntentRailError",
    "IntentExpiredError",
    "InvalidSignatureError",
    "ConstraintViolationError",
    "PreconditionsFailedError",
    "NetworkMismatchError",
    "UnsupportedVersionError",
    "SerializationError",
    "ValidationError",
    # Constants
    "INTENT_VERSION",
    "SUPPORTED_VERSIONS",
    "SOL_MINT",
    "SYSTEM_PROGRAM_ID",
    "TOKEN_PROGRAM_ID",
]

