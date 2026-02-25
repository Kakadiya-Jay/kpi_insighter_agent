# app/core/visual/time_resolver.py

from datetime import datetime
from dateutil.relativedelta import relativedelta
from .time_models import TimeWindow, FiscalConfig


class PeriodResolver:

    def __init__(self, today: datetime, fiscal_config: FiscalConfig):
        self.today = today
        self.fiscal_config = fiscal_config

    def resolve(self, keyword: str, granularity: str) -> TimeWindow:

        if keyword == "this_month":
            start = self.today.replace(day=1)
            end = start + relativedelta(months=1)

        elif keyword == "this_year":
            start = self.today.replace(month=1, day=1)
            end = start + relativedelta(years=1)

        elif keyword == "this_fiscal_year":
            start = self._fiscal_year_start(self.today)
            end = start + relativedelta(years=1)

        elif keyword == "last_year":
            start = self.today.replace(month=1, day=1) - relativedelta(years=1)
            end = start + relativedelta(years=1)

        else:
            raise ValueError(f"Unsupported period keyword: {keyword}")

        return TimeWindow(start, end, granularity)

    def _fiscal_year_start(self, date: datetime):
        month = self.fiscal_config.fiscal_year_start_month

        if date.month < month:
            return datetime(date.year - 1, month, 1)
        else:
            return datetime(date.year, month, 1)