# app/api/main.py

import os
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv

from app.data.data_loader import load_finance_data
from app.infrastructure.llm_client import LLMClient
from app.core.visual.engine import VisualEngine
from app.schemas.request_schema import VisualQueryRequest

# Load environment variables
load_dotenv()

app = FastAPI(title="KPI Insighter - Visual Engine")

# ---- Initialize Infrastructure Once ---- #

DATA_PATH = "dataset/clean_saas_sales_kpi_data.csv"
MODEL_NAME = "openai/gpt-oss-120b"

df = load_finance_data(DATA_PATH)
llm_client = LLMClient()

visual_engine = VisualEngine(
    df=df,
    llm_client=llm_client,
    model_name=MODEL_NAME
)

# user_query = "Show revenue YoY for year 2025"
# result = visual_engine.run(user_query=user_query)
# print(result)
# print("=======")
# print(result["chart"])
# print("=======\n")


# ---- API Endpoint ---- #

@app.post("/visual")
def generate_visual(request: VisualQueryRequest):

    try:
        result = visual_engine.run(request.query)
        return result

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))