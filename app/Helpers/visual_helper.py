import json
import matplotlib.pyplot as plt

# -----------------------------
# ALLOWED CONFIGURATION
# -----------------------------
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


class VisualHelper:
    def extract_visual_intent(requirement_text, client, model_name):

        system_prompt = """
    You are a structured visualisation intent parser.

    Return ONLY JSON.

    Structure:

    {
      "chart_type": "",
      "metric": "",
      "dimension": "",
      "aggregation": "",
      "metric_x": "",
      "metric_y": "",
      "filters": {
          "year": "",
          "quarter": "",
          "month": ""
      },
      "compare_dimension": ""
    }

    Rules:
    - Detect time filters like "for 2025".
    - Detect comparison like "compare 2024 and 2025".
    - Do not include explanation.
    """

        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": requirement_text}
            ],
            temperature=0
        )

        raw = response.choices[0].message.content

        try:
            return json.loads(raw)
        except:
            raise ValueError(f"Invalid JSON returned:\n{raw}")

    def validate_intent(intent):
        try:
            chart_type = intent.get("chart_type")

            if chart_type not in ALLOWED_CHARTS:
                raise ValueError("Unsupported chart type.")

            if chart_type in ["line", "bar"]:
                if intent["metric"] not in ALLOWED_METRICS:
                    raise ValueError("Invalid metric.")
                if intent["dimension"] not in ALLOWED_DIMENSIONS:
                    raise ValueError("Invalid dimension.")
                if intent["aggregation"] not in ALLOWED_AGGREGATIONS:
                    raise ValueError("Invalid aggregation.")

            elif chart_type == "histogram":
                if intent["metric"] not in ALLOWED_METRICS:
                    raise ValueError("Invalid metric for histogram.")

            elif chart_type == "scatter":
                if intent["metric_x"] not in ALLOWED_METRICS:
                    raise ValueError("Invalid X metric.")
                if intent["metric_y"] not in ALLOWED_METRICS:
                    raise ValueError("Invalid Y metric.")
        except ValueError as e:
            return {
                "Error": str(e),
                "Suggestion": "Write your query within the scope of your dataset."
            }
        except Exception as e:
            return {
                "Error": str(e),
                "Suggestion": "Write your query within the scope of your dataset or the error is from developer side contact them."
            }

    def apply_filters(df, intent):

        filters = intent.get("filters", {})

        if filters.get("year"):
            if isinstance(filters["year"], list):
                df = df[df["year"].isin(filters["year"])]
            else:
                df = df[df["year"] == int(filters["year"])]

        if filters.get("quarter"):
            df = df[df["quarter"] == filters["quarter"]]

        if filters.get("month"):
            df = df[df["month"] == int(filters["month"])]

        return df

    def aggregate_data(df, intent):

        chart_type = intent["chart_type"]
        compare_dimension = intent.get("compare_dimension")

        if chart_type in ["line", "bar"]:

            metric = intent["metric"]
            dimension = intent["dimension"]
            aggregation = intent["aggregation"]

            group_fields = [dimension]

            if compare_dimension and compare_dimension != dimension:
                group_fields.append(compare_dimension)

            # Remove duplicates just in case
            group_fields = list(dict.fromkeys(group_fields))

            if aggregation == "sum":
                agg_df = df.groupby(group_fields)[metric].sum().reset_index()
            elif aggregation == "mean":
                agg_df = df.groupby(group_fields)[metric].mean().reset_index()
            elif aggregation == "count":
                agg_df = df.groupby(group_fields)[metric].count().reset_index()

            return agg_df

        elif chart_type == "histogram":
            return df[[intent["metric"]]]

        elif chart_type == "scatter":
            return df[[intent["metric_x"], intent["metric_y"]]]

    def render_visual(data, intent):

        chart_type = intent["chart_type"]
        compare_dimension = intent.get("compare_dimension")

        plt.figure(figsize=(7, 5))

        if chart_type in ["line", "bar"]:

            if compare_dimension:

                unique_groups = data[compare_dimension].unique()

                for group in unique_groups:
                    subset = data[data[compare_dimension] == group]
                    x = subset[intent["dimension"]]
                    y = subset[intent["metric"]]

                    if chart_type == "line":
                        plt.plot(x, y, label=f"{compare_dimension}: {group}")
                    else:
                        plt.bar(x.astype(str) + f" ({group})", y)

                plt.legend()

            else:
                x = data[intent["dimension"]]
                y = data[intent["metric"]]

                if chart_type == "line":
                    plt.plot(x, y)
                else:
                    plt.bar(x, y)

            plt.title(f"{intent['aggregation'].capitalize()} {intent['metric']} by {intent['dimension']}")
            plt.xlabel(intent["dimension"])
            plt.ylabel(intent["metric"])

        elif chart_type == "histogram":
            metric = intent["metric"]
            plt.hist(data[metric], bins=20)
            plt.title(f"Distribution of {metric}")
            plt.xlabel(metric)
            plt.ylabel("Frequency")

        elif chart_type == "scatter":
            x_metric = intent["metric_x"]
            y_metric = intent["metric_y"]
            plt.scatter(data[x_metric], data[y_metric])
            plt.title(f"{y_metric} vs {x_metric}")
            plt.xlabel(x_metric)
            plt.ylabel(y_metric)

        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    def build_chart_evidence(df_filtered, aggregated_data, intent):

        evidence = {}

        evidence["intent"] = intent
        evidence["rows_used"] = len(df_filtered)
        evidence["aggregation_shape"] = aggregated_data.shape
        evidence["columns"] = list(aggregated_data.columns)

        if intent["chart_type"] in ["line", "bar"]:
            metric = intent["metric"]

            evidence["max_value"] = float(aggregated_data[metric].max())
            evidence["min_value"] = float(aggregated_data[metric].min())
            evidence["mean_value"] = float(aggregated_data[metric].mean())

        evidence["data_preview"] = aggregated_data.head(5).to_dict()

        return evidence

    def generate_explanation(data, intent):

        if intent["chart_type"] in ["line", "bar"]:

            metric = intent["metric"]

            max_val = data[metric].max()
            min_val = data[metric].min()

            return f"""
    Analysis Summary:
    - Highest {metric}: {max_val:,.2f}
    - Lowest {metric}: {min_val:,.2f}
    - Total data points: {len(data)}
    """

        elif intent["chart_type"] == "histogram":
            metric = intent["metric"]
            return f"""
    Analysis Summary:
    - Mean: {data[metric].mean():,.2f}
    - Std Dev: {data[metric].std():,.2f}
    """

        elif intent["chart_type"] == "scatter":
            return "Analysis Summary: Scatter plot shows relationship pattern between selected variables."

    def generate_llm_chart_explanation(chart_evidence, intent, explanation, client, model_name):

        system_prompt = """
    You are a business data analyst.

    Rules:
    - Use ONLY the provided chart evidence and analysis summary.
    - Do NOT invent numbers.
    - Do NOT recalculate values.
    - If information is missing, say "insufficient data".
    - Explain in simple language suitable for non-technical users.
    - Provide concise explanation (max 200 words).
    Return plain text only.
    """

        payload = {
            "intent": intent,
            "analysis_summary": explanation,
            "chart_evidence": chart_evidence
        }

        user_prompt = f"""
    Chart Context:
    {json.dumps(payload, indent=2)}

    Explain this chart clearly for an end user.
    """

        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.05
        )

        return response.choices[0].message.content.strip()
