"""
IntentRail Verification

Verify intent manifests and signatures.
"""

from typing import List, Optional, Union
from dataclasses import dataclass, field
from nacl.signing import VerifyKey
from nacl.exceptions import BadSignatureError
import base58

from .schema import IntentManifest
from .hash import hash_manifest
from .constants import SUPPORTED_VERSIONS


@dataclass
class VerifyOptions:
    """Verification options."""

    skip_expiry: bool = False
    skip_signatures: bool = False
    required_signers: List[str] = field(default_factory=list)
    expected_network: Optional[str] = None


@dataclass
class VerificationError:
    """Verification error."""

    code: str
    message: str
    field: Optional[str] = None


@dataclass
class VerificationResult:
    """Verification result."""

    ok: bool
    errors: List[VerificationError]


def verify_intent(
    manifest: Union[IntentManifest, dict],
    options: Optional[VerifyOptions] = None,
) -> VerificationResult:
    """
    Verify an intent manifest.

    Checks:
    - Version compatibility
    - Expiration
    - Signature validity (ed25519)
    - Required signers (if specified)
    - Network match (if specified)
    """
    if options is None:
        options = VerifyOptions()

    # Convert dict to IntentManifest if needed
    if isinstance(manifest, dict):
        manifest = IntentManifest(**manifest)

    errors: List[VerificationError] = []

    # Version check
    if manifest.intent_version not in SUPPORTED_VERSIONS:
        errors.append(
            VerificationError(
                code="UNSUPPORTED_VERSION",
                message=f"Unsupported version: {manifest.intent_version}",
                field="intent_version",
            )
        )

    # Expiration check
    if not options.skip_expiry and manifest.is_expired():
        errors.append(
            VerificationError(
                code="INTENT_EXPIRED",
                message=f"Intent expired at {manifest.expires_at}",
                field="expires_at",
            )
        )

    # Network check
    if options.expected_network and manifest.network != options.expected_network:
        errors.append(
            VerificationError(
                code="NETWORK_MISMATCH",
                message=f"Expected network {options.expected_network}, got {manifest.network}",
                field="network",
            )
        )

    # Signature verification
    if not options.skip_signatures and manifest.signatures:
        manifest_hash = hash_manifest(manifest)

        for sig in manifest.signatures:
            try:
                is_valid = _verify_signature_internal(
                    sig.signer, sig.signature, manifest_hash
                )
                if not is_valid:
                    errors.append(
                        VerificationError(
                            code="INVALID_SIGNATURE",
                            message=f"Invalid signature from {sig.signer}",
                            field=f"signatures[{sig.signer}]",
                        )
                    )
            except Exception as e:
                errors.append(
                    VerificationError(
                        code="INVALID_SIGNATURE",
                        message=f"Failed to verify signature from {sig.signer}: {e}",
                        field=f"signatures[{sig.signer}]",
                    )
                )

    # Required signers check
    if options.required_signers:
        signers = set(s.signer for s in manifest.signatures)
        for required in options.required_signers:
            if required not in signers:
                errors.append(
                    VerificationError(
                        code="INVALID_SIGNATURE",
                        message=f"Missing required signature from {required}",
                        field="signatures",
                    )
                )

    return VerificationResult(ok=len(errors) == 0, errors=errors)


def verify_signature(
    manifest: Union[IntentManifest, dict],
    signer: str,
) -> bool:
    """Verify a single signature."""
    if isinstance(manifest, dict):
        manifest = IntentManifest(**manifest)

    sig = next((s for s in manifest.signatures if s.signer == signer), None)
    if sig is None:
        return False

    try:
        manifest_hash = hash_manifest(manifest)
        return _verify_signature_internal(sig.signer, sig.signature, manifest_hash)
    except Exception:
        return False


def _verify_signature_internal(signer: str, signature: str, message_hash: bytes) -> bool:
    """Internal signature verification."""
    try:
        # Decode base58 public key
        pubkey_bytes = base58.b58decode(signer)
        if len(pubkey_bytes) != 32:
            return False

        # Decode base58 signature
        sig_bytes = base58.b58decode(signature)
        if len(sig_bytes) != 64:
            return False

        # Verify using PyNaCl
        verify_key = VerifyKey(pubkey_bytes)
        verify_key.verify(message_hash, sig_bytes)
        return True
    except BadSignatureError:
        return False
    except Exception:
        return False

