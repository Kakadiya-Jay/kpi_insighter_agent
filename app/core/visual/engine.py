# app/core/visual/engine.py

from .intent_parser import IntentParser
from .validator import IntentValidator
from .filter_engine import FilterEngine
from .aggregation_engine import AggregationEngine
from .chart_builder import ChartBuilder
from .evidence_builder import EvidenceBuilder
from .explanation_engine import ExplanationEngine
from .intent_normalizer import IntentNormalizer


class VisualEngine:

    def __init__(self, df, llm_client, model_name: str):
        self.df = df.copy()
        self.llm_client = llm_client
        self.model_name = model_name

    def run(self, user_query: str) -> dict:

        # 1.1 Parse Intent
        intent = IntentParser(self.llm_client, self.model_name).parse(user_query)

        # 1.2 Normalize Intent
        intent = IntentNormalizer().normalize(intent)

        # 2. Validate Intent
        IntentValidator().validate(intent)

        # 3. Apply Filters
        filtered_df = FilterEngine(self.df).apply(intent)

        # 4. Aggregate
        aggregated_df = AggregationEngine().aggregate(filtered_df, intent)

        # 5. Build Chart Payload (NO matplotlib)
        chart_payload = ChartBuilder().build(aggregated_df, intent)

        # 6. Build Evidence
        evidence = EvidenceBuilder().build(filtered_df, aggregated_df, intent)

        # 7. Generate Explanation
        explanation = ExplanationEngine(
            self.llm_client,
            self.model_name
        ).generate(intent, evidence)

        return {
            "status": "success",
            "intent": intent,
            "chart": chart_payload,
            "evidence": evidence,
            "explanation": explanation
        }