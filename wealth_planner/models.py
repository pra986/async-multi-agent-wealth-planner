from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class SpecialistName(str, Enum):
    TAGGER = "tagger"
    REPORTER = "reporter"
    CHARTER = "charter"
    RETIREMENT = "retirement"


class StageState(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETE = "COMPLETE"
    FAILED = "FAILED"


class JobStatus(str, Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETE = "COMPLETE"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"


class PortfolioPosition(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=16)
    asset_class: str = Field(..., min_length=1)
    shares: float = Field(..., gt=0)
    market_value_usd: float = Field(..., ge=0.0)
    cost_basis_usd: float = Field(..., ge=0.0)
    sector: str | None = None
    account_type: str = Field(default="taxable")

    @field_validator("symbol")
    @classmethod
    def normalize_symbol(cls, value: str) -> str:
        return value.strip().upper()


class ChartAllocation(BaseModel):
    category: str = Field(..., min_length=1)
    weight_pct: float = Field(..., ge=0.0, le=100.0)
    amount_usd: float = Field(..., ge=0.0)


class SpecialistStageStatus(BaseModel):
    stage: SpecialistName
    status: StageState = StageState.PENDING
    attempts: int = Field(default=0, ge=0)
    output: dict[str, Any] | None = None
    error: str | None = None
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class AnalysisJobRecord(BaseModel):
    job_id: str
    clerk_user_id: str = Field(..., min_length=1)
    idempotency_key: str = Field(..., min_length=1)
    status: JobStatus = JobStatus.QUEUED
    positions: list[PortfolioPosition] = Field(default_factory=list)
    stages: dict[SpecialistName, SpecialistStageStatus] = Field(
        default_factory=lambda: {
            stage: SpecialistStageStatus(stage=stage) for stage in SpecialistName
        }
    )
    chart_allocations: list[ChartAllocation] = Field(default_factory=list)
    report_markdown: str | None = None
    retirement_projection: dict[str, Any] | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
