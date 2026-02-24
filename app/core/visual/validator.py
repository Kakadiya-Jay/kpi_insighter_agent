# app/core/visual/validator.py

ALLOWED_METRICS = [
    "revenue",
    "profit",
    "monthly_recurring_revenue",
    "churn_rate",
    "conversion_rate",
    "customer_acquisition_cost",
    "customer_lifetime_value",
    "profit_margin"
]

ALLOWED_DIMENSIONS = [
    "year",
    "quarter",
    "month",
    "region",
    "department",
    "product"
]

ALLOWED_AGGREGATIONS = ["sum", "mean", "count"]
ALLOWED_CHARTS = ["line", "bar", "scatter", "histogram"]


class IntentValidator:

    def validate(self, intent: dict):

        chart_type = intent.get("chart_type")

        if chart_type not in ALLOWED_CHARTS:
            raise ValueError("Unsupported chart type.")

        if chart_type in ["line", "bar"]:
            self._validate_line_bar(intent)

        elif chart_type == "histogram":
            self._validate_histogram(intent)

        elif chart_type == "scatter":
            self._validate_scatter(intent)

        self._validate_logical_consistency(intent)

    def _validate_line_bar(self, intent):
        if intent.get("metric") not in ALLOWED_METRICS:
            raise ValueError("Invalid metric.")

        if intent.get("dimension") not in ALLOWED_DIMENSIONS:
            raise ValueError("Invalid dimension.")

        if intent.get("aggregation") not in ALLOWED_AGGREGATIONS:
            raise ValueError("Invalid aggregation.")

    def _validate_histogram(self, intent):
        if intent.get("metric") not in ALLOWED_METRICS:
            raise ValueError("Invalid metric for histogram.")

    def _validate_scatter(self, intent):
        if intent.get("metric_x") not in ALLOWED_METRICS:
            raise ValueError("Invalid X metric.")
        if intent.get("metric_y") not in ALLOWED_METRICS:
            raise ValueError("Invalid Y metric.")

    def _validate_logical_consistency(self, intent):

        dimension = intent.get("dimension")
        compare_dimension = intent.get("compare_dimension")
        metric = intent.get("metric")

        if compare_dimension and compare_dimension == dimension:
            intent["compare_dimension"] = None

        if metric and metric == dimension:
            raise ValueError("Metric cannot be same as dimension.")