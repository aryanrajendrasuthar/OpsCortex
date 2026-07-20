import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field

# --- Auth ---


class RegisterRequest(BaseModel):
    org_name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    password: str = Field(min_length=12, max_length=256)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    totp_code: str | None = Field(default=None, min_length=6, max_length=6)


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    mfa_required: bool = False


class MfaEnrollResponse(BaseModel):
    secret: str
    provisioning_uri: str


class MfaVerifyRequest(BaseModel):
    totp_code: str = Field(min_length=6, max_length=6)


class ApiKeyCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class ApiKeyCreateResponse(BaseModel):
    id: uuid.UUID
    name: str
    key_prefix: str
    api_key: str  # shown once, never retrievable again
    created_at: datetime


# --- Ingest ---


class IngestSampleRequest(BaseModel):
    service_name: str = Field(min_length=1, max_length=255)
    path_template: str = Field(min_length=1, max_length=512)
    http_method: str = Field(min_length=1, max_length=10)
    status_code: int = Field(ge=100, le=599)
    request_body: dict[str, Any] | None = None
    response_body: dict[str, Any] | None = None
    consumer_service_name: str | None = Field(default=None, max_length=255)


class IngestResponse(BaseModel):
    accepted: bool


# --- Services / contracts / consumers ---


class ServiceOut(BaseModel):
    id: uuid.UUID
    name: str
    created_at: datetime


class ContractVersionOut(BaseModel):
    id: uuid.UUID
    version_number: int
    json_schema: dict[str, Any]
    sample_count: int
    is_baseline: bool
    inferred_at: datetime


class ContractOut(BaseModel):
    id: uuid.UUID
    service_id: uuid.UUID
    path_template: str
    http_method: str
    status_code_class: str
    current_version: ContractVersionOut | None


class ConsumerOut(BaseModel):
    service_id: uuid.UUID
    service_name: str
    auto_discovered: bool
    last_seen_at: datetime


class AddConsumerRequest(BaseModel):
    consumer_service_name: str = Field(min_length=1, max_length=255)


# --- Violations ---


class ViolationOut(BaseModel):
    id: uuid.UUID
    contract_id: uuid.UUID
    severity: Literal["breaking", "additive"]
    field_path: str
    description: str
    llm_explanation: str | None
    status: Literal["open", "resolved", "ignored"]
    created_at: datetime


class ResolveViolationRequest(BaseModel):
    resolution_note: str | None = Field(default=None, max_length=2000)


# --- Validate (CI gate) ---


class ValidateRequest(BaseModel):
    service_name: str = Field(min_length=1, max_length=255)
    version: str = Field(min_length=1, max_length=255)
    override_breaking: bool = False


class ValidateResponse(BaseModel):
    service_name: str
    version: str
    baseline: bool
    passed: bool
    breaking_violations: list[ViolationOut]
    additive_violations: list[ViolationOut]
    overridden: bool = False
