# app/core/visual/intent_parser.py

import json


class IntentParser:

    def __init__(self, client, model_name: str):
        self.client = client
        self.model_name = model_name

    def parse(self, user_query: str) -> dict:

        system_prompt = """
You are a structured visualization intent parser.

Return ONLY JSON.

Structure:

{
  "chart_type": "line | bar | scatter | histogram",
  "metric": "",
  "dimension": "",
  "aggregation": "",
  "metric_x": "",
  "metric_y": "",
  "filters": {
      "year": "",
      "quarter": "",
      "month": "",
      "region": "",
      "department": "",
      "product": ""
  },
  "compare_dimension": ""
}

Rules:
- Detect time filters like "for 2025".
- Detect quarter references like "Q2 2025".
- Detect comparison like "compare 2024 and 2025".
- Do not include explanation.
- chart_type MUST be one of: line, bar, scatter, histogram.
- If user says "compare", use "bar".
- If user references time progression, use "line".
- Never invent new chart types.
- Never leave chart_type empty.
"""

        response = self.client.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_query}
            ],
            temperature=0
        )

        raw = response.choices[0].message.content.strip()

        try:
            parsed_intent = json.loads(raw)
        except Exception:
            raise ValueError(f"Invalid JSON returned from LLM:\n{raw}")

        # --------------------------------------------------
        # CRITICAL: Attach raw query for rule-based time detection
        # --------------------------------------------------
        parsed_intent["raw_query"] = user_query

        return parsed_intent