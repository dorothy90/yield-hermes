"""Result contracts shared by the vendored Yield tools (from harness/types.py)."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Annotated, Any
from zoneinfo import ZoneInfo

from pydantic import AfterValidator, BaseModel, ConfigDict, Field


EMPTY_RESULT_SUMMARY = "결과 0건"
WAFER_MAP_CONTRACT_VERSION = 'wafer-map-evidence/v1'
PLANT_TIMEZONE = "Asia/Seoul"
PLANT_TIME_RULE = ("A time without an offset is plant local time (KST, Asia/Seoul); "
                   "a time with an offset is converted to KST.")


def plant_local(value: datetime) -> datetime:
    """The one time rule: naive means KST wall time, so an offset-bearing bound becomes KST wall time."""
    if value.utcoffset() is None:
        return value.replace(tzinfo=None)
    return value.astimezone(ZoneInfo(PLANT_TIMEZONE)).replace(tzinfo=None)


PlantTime = Annotated[datetime, AfterValidator(plant_local)]


def check_period_order(start: datetime | None, end: datetime | None) -> None:
    """Refuse a reversed period with the corrected call, so the caller fixes the bounds instead of dropping them."""
    if start is None or end is None or end > start:
        return
    day = start.replace(hour=0, minute=0, second=0, microsecond=0)
    raise ValueError(
        f"end_time ({end.isoformat()}) must be after start_time ({start.isoformat()}), both in KST. "
        f"{PLANT_TIME_RULE} Correct only start_time/end_time and keep every other argument unchanged, "
        f"e.g. one KST day: start_time='{day.isoformat()}', end_time='{(day + timedelta(days=1)).isoformat()}'.")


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
