"""
IntentRail Error Types

Structured error types matching the TypeScript/Rust implementations.
"""

from typing import Optional, List
from dataclasses import dataclass


class IntentRailError(Exception):
    """Base error class for IntentRail errors."""

    code: str = "INTENTRAIL_ERROR"

    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        expected: Optional[str] = None,
        actual: Optional[str] = None,
    ):
        super().__init__(message)
        self.message = message
        self.field = field
        self.expected = expected
        self.actual = actual

    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        result = {"code": self.code, "message": self.message}
        if self.field:
            result["field"] = self.field
        if self.expected:
            result["expected"] = self.expected
        if self.actual:
            result["actual"] = self.actual
        return result


class IntentExpiredError(IntentRailError):
    """Thrown when an intent has passed its expiration time."""

    code = "INTENT_EXPIRED"

    def __init__(self, expires_at: str, current_time: Optional[str] = None):
        message = f"Intent expired at {expires_at}"
        if current_time:
            message += f", current time is {current_time}"
        super().__init__(
            message=message,
            field="expires_at",
            expected=f"time before {expires_at}",
            actual=current_time,
        )


class InvalidSignatureError(IntentRailError):
    """Thrown when signature verification fails."""

    code = "INVALID_SIGNATURE"

    def __init__(self, message: str = "Signature verification failed", signer: Optional[str] = None):
        field = f"signatures[{signer}]" if signer else "signatures"
        super().__init__(message=message, field=field)


class ConstraintViolationError(IntentRailError):
    """Thrown when intent constraints are violated."""

    code = "CONSTRAINT_VIOLATION"

    def __init__(
        self,
        constraint: str,
        expected: str,
        actual: str,
        message: Optional[str] = None,
    ):
        super().__init__(
            message=message or f"Constraint violation: {constraint}",
            field=constraint,
            expected=expected,
            actual=actual,
        )


class PreconditionsFailedError(IntentRailError):
    """Thrown when preconditions are not met."""

    code = "PRECONDITIONS_FAILED"

    def __init__(self, precondition: str, message: Optional[str] = None):
        super().__init__(
            message=message or f"Precondition failed: {precondition}",
            field=precondition,
        )


class NetworkMismatchError(IntentRailError):
    """Thrown when the network doesn't match."""

    code = "NETWORK_MISMATCH"

    def __init__(self, expected: str, actual: str):
        super().__init__(
            message=f"Network mismatch: expected {expected}, got {actual}",
            field="network",
            expected=expected,
            actual=actual,
        )


class UnsupportedVersionError(IntentRailError):
    """Thrown when the intent version is not supported."""

    code = "UNSUPPORTED_VERSION"

    def __init__(self, version: str, supported_versions: Optional[List[str]] = None):
        supported = supported_versions or ["1.0"]
        super().__init__(
            message=f"Unsupported intent version: {version}. Supported: {', '.join(supported)}",
            field="intent_version",
            expected=", ".join(supported),
            actual=version,
        )


class SerializationError(IntentRailError):
    """Thrown when JSON serialization/deserialization fails."""

    code = "SERIALIZATION_ERROR"

    def __init__(self, message: str, cause: Optional[Exception] = None):
        super().__init__(message=message)
        self.__cause__ = cause


class ValidationError(IntentRailError):
    """Thrown when schema validation fails."""

    code = "VALIDATION_ERROR"

    def __init__(self, issues: List[dict]):
        self.issues = issues
        messages = [f"{i.get('path', 'root')}: {i.get('message', 'invalid')}" for i in issues]
        super().__init__(message=f"Validation failed: {'; '.join(messages)}")

