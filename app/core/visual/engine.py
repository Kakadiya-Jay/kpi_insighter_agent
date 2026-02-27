# app/core/visual/engine.py

from .intent_parser import IntentParser
from .validator import IntentValidator
from .filter_engine import FilterEngine
from .aggregation_engine import AggregationEngine
from .chart_builder import ChartBuilder
from .evidence_builder import EvidenceBuilder
from .explanation_engine import ExplanationEngine
from .intent_normalizer import IntentNormalizer
from .time_engine import TimeIntelligenceEngine
import traceback
from app.core.exceptions import KPIEngineError

class VisualEngine:

    def __init__(self, df, llm_client, model_name: str):
        self.df = df.copy()
        self.llm_client = llm_client
        self.model_name = model_name

    def run(self, user_query: str) -> dict:

        try:

            # 1.1 Parse Intent
            intent = IntentParser(self.llm_client, self.model_name).parse(user_query)
            print(f"Parsed Intent: \n{intent}\n---\n")

            # 1.2 Normalize Intent
            intent = IntentNormalizer().normalize(intent)
            print(f"Normalized Intent: \n{intent}\n---\n")

            # 2. Validate Intent
            IntentValidator().validate(intent)

            # 3. Apply Filters
            filtered_df = FilterEngine(self.df).apply(intent)
            # print(f"Intent Filtered Dataframe: \n{filtered_df}\n---\n")

            # 4. Apply Time Intelligence (if applicable)

            time_engine = TimeIntelligenceEngine(
                filtered_df,
                date_column="date"  # make sure this matches your dataset
            )

            # Detect if time_intent exists inside normalized intent
            time_intent = intent.get("time_intent")
            print(f"Time Intent: \n{time_intent}\n---\n")

            if time_intent:
                time_result = time_engine.execute(
                    time_intent,
                    metric_func=lambda df: AggregationEngine().aggregate(df, intent)
                )

                # For now, bypass normal aggregation
                aggregated_df = time_result

            else:
                aggregated_df = AggregationEngine().aggregate(filtered_df, intent)

            if isinstance(aggregated_df, dict) and "base" in aggregated_df:
                return {
                    "type": "comparison_card",
                    "data": aggregated_df
                }

            # print(f"Aggregated Dataframe: \n{aggregated_df}\n---\n")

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

        except KPIEngineError as ke:
            # Controlled error
            print("ENGINE ERROR:")
            print(ke.internal_message)

            return {
                "status": "error",
                "message": ke.user_message
            }

        except Exception as e:
            # Unexpected error
            print("UNEXPECTED ERROR:")
            traceback.print_exc()

            return {
                "status": "error",
                "message": "Something went wrong while processing your request. Please try again.\n"
            }