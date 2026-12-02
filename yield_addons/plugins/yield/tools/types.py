"""Result contracts shared by the vendored Yield tools (from harness/types.py)."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


EMPTY_RESULT_SUMMARY = "결과 0건"
WAFER_MAP_CONTRACT_VERSION = 'wafer-map-evidence/v1'


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ResultTable(Contract):
    table_id: str = Field(min_length=1)
    title: str
    rows: list[dict]
    columns: list[str] = Field(default_factory=list)
    units: dict[str, str] = Field(default_factory=dict)
    complete: bool
    missing_reason: str | None = None


class StreamedResultTable(ResultTable):
    # Only built by the Oracle reader. Tool-supplied ResultTable payloads cannot select a host file.
    source: Any = Field(exclude=True)
    source_digest: str
    total_rows: int = Field(ge=0)


class ResultPage(Contract):
    table_id: str = Field(min_length=1)
    source_total_rows: int = Field(ge=0)
    offset: int = Field(ge=0)
    limit: int = Field(ge=1, le=1000)
