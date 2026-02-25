# app/core/visual/time_models.py

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class TimeWindow:
    start_date: datetime
    end_date: datetime
    granularity: str  # day, month, quarter, year


@dataclass
class TimeIntent:
    base_period_keyword: str
    granularity: str
    comparison_type: Optional[str] = None
    rolling: Optional[int] = None  # e.g., 12 for rolling 12 months


@dataclass
class FiscalConfig:
    fiscal_year_start_month: int = 4  # default April (India standard)