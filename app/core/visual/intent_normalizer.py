# app/core/visual/intent_normalizer.py

class IntentNormalizer:

    def normalize(self, intent: dict) -> dict:

        chart_type = intent.get("chart_type")

        if chart_type:
            chart_type = chart_type.lower().strip()

            alias_map = {
                "column": "bar",
                "comparison": "bar",
                "time series": "line",
                "timeseries": "line"
            }

            chart_type = alias_map.get(chart_type, chart_type)

            intent["chart_type"] = chart_type

        filters = intent.get("filters", {}) or {}
        normalized_filters = {}

        for key, value in filters.items():

            if value in ["", None]:
                continue

            # ---- YEAR ----
            if key == "year":
                normalized_filters[key] = int(value)

            # ---- MONTH ----
            elif key == "month":
                normalized_filters[key] = int(value)

            # ---- QUARTER ----
            elif key == "quarter":
                # Dataset format: "Q1", "Q2"
                if isinstance(value, int):
                    normalized_filters[key] = f"Q{value}"
                elif isinstance(value, str):
                    value = value.upper().strip()
                    if not value.startswith("Q"):
                        value = f"Q{value}"
                    normalized_filters[key] = value

            # ---- REGION / DEPARTMENT / PRODUCT ----
            elif key in ["region", "department", "product"]:
                if isinstance(value, str):
                    normalized_filters[key] = value.strip()
                else:
                    normalized_filters[key] = value

            else:
                normalized_filters[key] = value

        intent["filters"] = normalized_filters

        # ---- DEFAULT DIMENSION FALLBACK ----

        if not intent.get("dimension") and intent.get("chart_type") in ["bar", "line"]:
            intent["dimension"] = "year"

        # ---- DEFAULT AGGREGATION ----

        if not intent.get("aggregation") and intent.get("chart_type") in ["bar", "line"]:
            intent["aggregation"] = "sum"

        return intent
