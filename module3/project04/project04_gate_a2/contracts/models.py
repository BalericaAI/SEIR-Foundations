"""Shared contracts. Never accept arbitrary URL/SQL/path or caller-supplied identity."""
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, AwareDatetime

class StrictModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

class AccountInput(StrictModel):
    account_id: int = Field(gt=0, le=999999999999)

class HistoryInput(AccountInput):
    limit: int = Field(default=20, ge=1, le=50)
    cursor: str | None = Field(default=None, max_length=512)

class AccountOutput(StrictModel):
    account_id: int
    display_name: str
    currency: Literal["USD"]
    balance: str = Field(pattern=r"^[0-9]+\.[0-9]{2}$")

class TransferItem(StrictModel):
    transfer_id: str
    created_at: AwareDatetime
    direction: Literal["IN", "OUT"]
    amount: str = Field(pattern=r"^[0-9]+\.[0-9]{2}$")
    counterparty_account: int

class HistoryOutput(StrictModel):
    account_id: int
    items: list[TransferItem]
    next_cursor: str | None = Field(default=None, max_length=512)

class ToolEnvelope(StrictModel):
    schema_version: Literal["1.0"] = "1.0"
    correlation_id: str
    observed_at: AwareDatetime
    data: AccountOutput | HistoryOutput
