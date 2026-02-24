# app/core/visual/explanation_engine.py

import json


class ExplanationEngine:

    def __init__(self, llm_client, model_name: str):
        self.client = llm_client
        self.model_name = model_name

    def generate(self, intent: dict, evidence: dict) -> str:

        system_prompt = """
You are a professional business data analyst.

Rules:
- Use ONLY the provided evidence.
- Do NOT invent numbers.
- Do NOT recalculate values.
- If data is insufficient, say "insufficient data".
- Keep explanation under 200 words.
- Write in simple, clear business language.
Return plain text only.
"""

        payload = {
            "intent": intent,
            "evidence": evidence
        }

        user_prompt = f"""
Chart Context:
{json.dumps(payload, indent=2)}

Explain this chart clearly for a non-technical business user.
"""

        response = self.client.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.05
        )

        return response.choices[0].message.content.strip()