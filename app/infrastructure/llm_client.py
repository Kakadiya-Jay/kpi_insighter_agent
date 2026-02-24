# app/infrastructure/llm_client.py

import os
from groq import Groq


class LLMClient:

    def __init__(self):
        api_key = os.getenv("API_KEY")

        if not api_key:
            raise ValueError("API_KEY not found in environment variables.")

        self.client = Groq(api_key=api_key)