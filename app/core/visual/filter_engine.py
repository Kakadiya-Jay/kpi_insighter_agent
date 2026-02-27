# app/core/visual/filter_engine.py

import pandas as pd
from app.core.exceptions import ValidationError


class FilterEngine:

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def apply(self, intent: dict) -> pd.DataFrame:

        filters = intent.get("filters", {}) or {}
        df_filtered = self.df

        for column, value in filters.items():

            if value in ["", None]:
                continue

            if column not in df_filtered.columns:
                raise ValidationError(
                    user_message="Invalid filter provided.",
                    internal_message=f"Invalid filter column: {column}"
                )

            if column in ["region", "department", "product"]:
                df_filtered = self._apply_string_filter(
                    df_filtered,
                    column,
                    value
                )
            else:
                if isinstance(value, list):
                    df_filtered = df_filtered[df_filtered[column].isin(value)]
                else:
                    df_filtered = df_filtered[df_filtered[column] == value]

        if df_filtered.empty:
            raise ValidationError(
                user_message="No data found for the selected filters.",
                internal_message="Filter resulted in empty dataframe."
            )

        return df_filtered

    def _apply_string_filter(self, df, column, value):

        df_column_normalized = df[column].str.lower().str.replace("-", " ").str.strip()

        if isinstance(value, list):
            normalized_values = [
                v.lower().replace("-", " ").strip() for v in value
            ]
            mask = df_column_normalized.isin(normalized_values)
        else:
            normalized_value = value.lower().replace("-", " ").strip()
            mask = df_column_normalized == normalized_value

        return df[mask]