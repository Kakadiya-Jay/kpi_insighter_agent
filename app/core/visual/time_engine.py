# app/core/visual/time_engine.py

import pandas as pd
from datetime import datetime
from dateutil.relativedelta import relativedelta

from .time_engine_helpers.time_models import TimeIntent, FiscalConfig
from .time_engine_helpers.time_resolver import PeriodResolver
from .time_engine_helpers.time_shift import TimeShiftRegistry
from app.core.exceptions import TimeIntelligenceError


class TimeIntelligenceEngine:

    def __init__(self, df: pd.DataFrame, date_column: str):
        self.df = df.copy()
        self.date_column = date_column
        self.df[date_column] = pd.to_datetime(self.df[date_column])
        self.fiscal_config = FiscalConfig()

    def execute(self, time_intent: TimeIntent, metric_func):

        try:

            resolver = PeriodResolver(datetime.today(), self.fiscal_config)

            base_window = resolver.resolve(
                time_intent.base_period_keyword,
                time_intent.granularity
            )

            if time_intent.rolling:
                base_window = self._apply_rolling(base_window, time_intent.rolling)

            base_df = self._slice(base_window)
            base_value = metric_func(base_df)

            if not time_intent.comparison_type:
                return {"base": base_value}

            compare_window = TimeShiftRegistry.apply_shift(
                base_window,
                time_intent.comparison_type
            )

            compare_df = self._slice(compare_window)
            compare_value = metric_func(compare_df)

            return self._compute_delta(base_value, compare_value)

        except Exception as e:
            raise TimeIntelligenceError(
                user_message="Unable to process the requested time comparison.",
                internal_message=str(e)
            )

    def _slice(self, window):
        return self.df[
            (self.df[self.date_column] >= window.start_date) &
            (self.df[self.date_column] < window.end_date)
        ]

    def _apply_rolling(self, window, periods):
        start = window.end_date - relativedelta(months=periods)
        return type(window)(start, window.end_date, window.granularity)

    def _compute_delta(self, base, compare):

        try:
            if compare == 0:
                pct = None
            else:
                pct = ((base - compare) / compare) * 100

            return {
                "base": base,
                "comparison": compare,
                "absolute_change": base - compare,
                "percentage_change": pct
            }

        except Exception as e:
            raise TimeIntelligenceError(
                user_message="Error calculating comparison metrics.",
                internal_message=str(e)
            )