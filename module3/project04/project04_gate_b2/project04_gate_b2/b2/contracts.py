"""Strict contracts for authorization decisions. No raw tokens or financial data."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

Tool = Literal['get_account_summary', 'get_transaction_history']
class Principal(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    subject: str = Field(min_length=1, max_length=256)
    issuer: str = Field(min_length=10)
    client_id: str = Field(min_length=1, max_length=256)
    scopes: list[str]
    roles: list[str]
    account_ids: list[int]

class ToolRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    tool: Tool
    account_id: int = Field(gt=0)
    limit: int | None = Field(default=None, ge=1, le=50)
    cursor: str | None = Field(default=None, max_length=512)
    purpose: Literal['investigation', 'audit', 'operations']

class AuthorizationInput(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    principal: Principal
    request: ToolRequest

class Decision(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    allow: bool
    reason: str = Field(max_length=100)
