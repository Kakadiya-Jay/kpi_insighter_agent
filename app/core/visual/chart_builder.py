# app/core/visual/chart_builder.py

import pandas as pd


class ChartBuilder:

    def build(self, df: pd.DataFrame, intent: dict) -> dict:

        chart_type = intent.get("chart_type")

        if chart_type in ["line", "bar"]:
            return self._build_line_bar(df, intent)

        elif chart_type == "histogram":
            metric = intent.get("metric")
            return {
                "type": "histogram",
                "values": df[metric].tolist()
            }

        elif chart_type == "scatter":
            return {
                "type": "scatter",
                "x": df[intent.get("metric_x")].tolist(),
                "y": df[intent.get("metric_y")].tolist()
            }

        else:
            raise ValueError("Unsupported chart type.")

    def _build_line_bar(self, df: pd.DataFrame, intent: dict) -> dict:

        dimension = intent.get("dimension")
        metric = intent.get("metric")
        compare_dimension = intent.get("compare_dimension")

        if compare_dimension:

            series_data = []

            for group in df[compare_dimension].unique():
                subset = df[df[compare_dimension] == group]

                series_data.append({
                    "name": str(group),
                    "x": subset[dimension].tolist(),
                    "y": subset[metric].tolist()
                })

            return {
                "type": intent.get("chart_type"),
                "series": series_data,
                "dimension": dimension,
                "metric": metric
            }

        else:
            return {
                "type": intent.get("chart_type"),
                "x": df[dimension].tolist(),
                "y": df[metric].tolist(),
                "dimension": dimension,
                "metric": metric
            }