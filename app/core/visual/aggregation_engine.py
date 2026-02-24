# app/core/visual/aggregation_engine.py

import pandas as pd


class AggregationEngine:

    def aggregate(self, df: pd.DataFrame, intent: dict) -> pd.DataFrame:

        chart_type = intent.get("chart_type")

        if chart_type in ["line", "bar"]:
            return self._aggregate_line_bar(df, intent)

        elif chart_type == "histogram":
            metric = intent.get("metric")
            return df[[metric]].copy()

        elif chart_type == "scatter":
            return df[[intent.get("metric_x"), intent.get("metric_y")]].copy()

        else:
            raise ValueError("Unsupported chart type.")

    def _aggregate_line_bar(self, df: pd.DataFrame, intent: dict) -> pd.DataFrame:

        metric = intent.get("metric")
        dimension = intent.get("dimension")
        compare_dimension = intent.get("compare_dimension")
        aggregation = intent.get("aggregation")

        group_fields = [dimension]

        if compare_dimension and compare_dimension != dimension:
            group_fields.append(compare_dimension)

        # Remove duplicates
        group_fields = list(dict.fromkeys(group_fields))

        if metric in group_fields:
            raise ValueError("Metric cannot be used as grouping field.")

        if aggregation == "sum":
            agg_df = df.groupby(group_fields, as_index=False)[metric].sum()

        elif aggregation == "mean":
            agg_df = df.groupby(group_fields, as_index=False)[metric].mean()

        elif aggregation == "count":
            agg_df = df.groupby(group_fields, as_index=False)[metric].count()

        else:
            raise ValueError("Invalid aggregation type.")

        if agg_df.empty:
            raise ValueError("Aggregation resulted in empty dataset.")

        return agg_df