"""
IntentRail Schema Types

Pydantic models for Intent Manifest validation.
"""

from typing import List, Optional, Literal
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
import re

# Type aliases
Network = Literal["mainnet-beta", "devnet"]
ActionType = Literal["swap", "transfer", "mint", "custom"]

# Base58 pattern
BASE58_PATTERN = re.compile(r"^[1-9A-HJ-NP-Za-km-z]+$")


def validate_base58(v: str) -> str:
    """Validate base58 encoded string."""
    if not BASE58_PATTERN.match(v):
        raise ValueError("Invalid base58 encoding")
    return v


class TokenAmount(BaseModel):
    """Token amount with mint address and base unit amount."""

    mint: str
    amount: str

    @field_validator("mint")
    @classmethod
    def validate_mint(cls, v: str) -> str:
        return validate_base58(v)

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("Amount must be a numeric string")
        return v


class Actor(BaseModel):
    """Actor information."""

    wallet_pubkey: str

    @field_validator("wallet_pubkey")
    @classmethod
    def validate_pubkey(cls, v: str) -> str:
        return validate_base58(v)


class Constraints(BaseModel):
    """Spending and receiving constraints."""

    max_spend: List[TokenAmount]
    min_receive: List[TokenAmount]
    allowed_programs: List[str]
    forbidden_accounts: List[str]

    @field_validator("allowed_programs", "forbidden_accounts")
    @classmethod
    def validate_addresses(cls, v: List[str]) -> List[str]:
        return [validate_base58(addr) for addr in v]


class RequiredAccount(BaseModel):
    """Required account precondition."""

    pubkey: str
    owner: Optional[str] = None
    data_hash: Optional[str] = None
    must_exist: bool

    @field_validator("pubkey", "owner")
    @classmethod
    def validate_pubkey(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return validate_base58(v)
        return v


class TokenAccountPrecondition(BaseModel):
    """Token account precondition."""

    owner: str
    mint: str
    must_exist: bool
    create_if_missing: Optional[bool] = None

    @field_validator("owner", "mint")
    @classmethod
    def validate_addresses(cls, v: str) -> str:
        return validate_base58(v)


class SlotRange(BaseModel):
    """Slot range constraint."""

    min: Optional[int] = None
    max: Optional[int] = None


class Preconditions(BaseModel):
    """Preconditions that must be satisfied before execution."""

    required_accounts: List[RequiredAccount]
    token_accounts: List[TokenAccountPrecondition]
    blockhash_ttl_seconds: int
    slot_range: Optional[SlotRange] = None


class ExecutionHints(BaseModel):
    """Execution hints for transaction building."""

    compute_unit_limit: Optional[int] = None
    priority_fee_micro_lamports: Optional[int] = None
    recommended_rpc: Optional[str] = None


class DappInfo(BaseModel):
    """dApp information."""

    name: str = Field(..., min_length=1, max_length=100)
    url: str


class Metadata(BaseModel):
    """Metadata for display and tracking."""

    dapp: DappInfo
    human_summary: str = Field(..., min_length=1, max_length=500)
    labels: Optional[List[str]] = None


class IntentSignature(BaseModel):
    """Signature entry."""

    signer: str
    signature: str

    @field_validator("signer", "signature")
    @classmethod
    def validate_base58_fields(cls, v: str) -> str:
        return validate_base58(v)


class IntentManifest(BaseModel):
    """Intent Manifest - the core data structure."""

    intent_version: Literal["1.0"]
    intent_id: str
    created_at: str
    expires_at: str
    chain: Literal["solana"]
    network: Network
    action: ActionType
    actor: Actor
    constraints: Constraints
    preconditions: Preconditions
    execution_hints: ExecutionHints
    metadata: Metadata
    signatures: List[IntentSignature]

    def is_expired(self) -> bool:
        """Check if the intent is expired."""
        try:
            expires = datetime.fromisoformat(self.expires_at.replace("Z", "+00:00"))
            return expires < datetime.now(expires.tzinfo)
        except ValueError:
            return True

    def is_signed_by_actor(self) -> bool:
        """Check if the intent is signed by the actor."""
        return any(s.signer == self.actor.wallet_pubkey for s in self.signatures)

    def signers(self) -> List[str]:
        """Get all signers."""
        return [s.signer for s in self.signatures]

    class Config:
        extra = "forbid"


class CreateIntentInput(BaseModel):
    """Input for creating a new intent."""

    intent_id: Optional[str] = None
    created_at: Optional[str] = None
    expires_at: str
    network: Network
    action: ActionType
    actor: Actor
    constraints: Constraints
    preconditions: Preconditions
    execution_hints: Optional[ExecutionHints] = None
    metadata: Metadata

