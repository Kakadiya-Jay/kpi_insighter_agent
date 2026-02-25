# app/core/visual/time_shift.py

from dateutil.relativedelta import relativedelta
from .time_models import TimeWindow


class TimeShiftRegistry:

    SHIFT_MAP = {
        "mom": {"months": -1},
        "yoy": {"years": -1},
        "qoq": {"months": -3},
    }

    @classmethod
    def apply_shift(cls, window: TimeWindow, comparison_type: str):

        if comparison_type not in cls.SHIFT_MAP:
            raise ValueError("Unsupported comparison type")

        delta = cls.SHIFT_MAP[comparison_type]

        new_start = window.start_date + relativedelta(**delta)
        new_end = window.end_date + relativedelta(**delta)

        return TimeWindow(new_start, new_end, window.granularity)