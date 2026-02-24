# app/core/visual/evidence_builder.py

import pandas as pd


class EvidenceBuilder:

    def build(
        self,
        df_filtered: pd.DataFrame,
        aggregated_df: pd.DataFrame,
        intent: dict
    ) -> dict:

        evidence = {
            "rows_used": int(len(df_filtered)),
            "aggregation_shape": list(aggregated_df.shape),
            "columns": list(aggregated_df.columns),
            "data_preview": aggregated_df.head(5).to_dict(orient="records")
        }

        chart_type = intent.get("chart_type")

        if chart_type in ["line", "bar"]:

            metric = intent.get("metric")

            evidence.update({
                "max_value": float(aggregated_df[metric].max()),
                "min_value": float(aggregated_df[metric].min()),
                "mean_value": float(aggregated_df[metric].mean())
            })

        elif chart_type == "histogram":
            metric = intent.get("metric")
            evidence.update({
                "mean_value": float(aggregated_df[metric].mean()),
                "std_dev": float(aggregated_df[metric].std())
            })

        return evidence