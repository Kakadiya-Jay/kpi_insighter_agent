# app/ui/streamlit_app.py

import streamlit as st
import pandas as pd

from app.data.data_loader import load_finance_data
from app.infrastructure.llm_client import LLMClient
from app.core.visual.engine import VisualEngine

from dotenv import load_dotenv
import os

load_dotenv()

# --------------------------------------------------
# Page Config
# --------------------------------------------------
st.set_page_config(
    page_title="KPI Insighter",
    layout="wide"
)

st.title("📊 KPI Insighter Agent")
st.markdown("Enterprise KPI Visualization Engine")


# --------------------------------------------------
# Initialize Backend (Once)
# --------------------------------------------------
@st.cache_resource
def init_engine():
    DATA_PATH = "dataset/clean_saas_sales_kpi_data.csv"
    MODEL_NAME = "openai/gpt-oss-120b"

    df = load_finance_data(DATA_PATH)
    llm_client = LLMClient()

    return VisualEngine(
        df=df,
        llm_client=llm_client,
        model_name=MODEL_NAME
    )

visual_engine = init_engine()


# --------------------------------------------------
# User Input
# --------------------------------------------------
query = st.text_input(
    "Ask a KPI question",
    placeholder="Example: Show revenue MoM"
)

run_button = st.button("Generate")


# --------------------------------------------------
# Execution
# --------------------------------------------------
if run_button and query:

    with st.spinner("Processing..."):
        result = visual_engine.run(query)

    if result.get("status") == "error":
        st.error(result["message"])
        st.stop()

    st.divider()

    # --------------------------------------------------
    # Case 1: Comparison Card (MoM, YoY, etc.)
    # --------------------------------------------------
    if result.get("type") == "comparison_card":

        data = result["data"]

        col1, col2, col3 = st.columns(3)

        col1.metric("Base Value", f"{data['base']:,.2f}")
        col2.metric("Comparison Value", f"{data['comparison']:,.2f}")
        col3.metric(
            "Percentage Change",
            f"{data['percentage_change']:.2f}%" if data["percentage_change"] else "N/A"
        )

    # --------------------------------------------------
    # Case 2: Standard Chart Response
    # --------------------------------------------------
    else:
        chart_data = result["chart"]

        st.subheader("Chart")

        if chart_data["type"] == "line":
            df_chart = pd.DataFrame({
                chart_data["dimension"]: chart_data["x"],
                chart_data["metric"]: chart_data["y"]
            })
            st.line_chart(df_chart.set_index(chart_data["dimension"]))

        elif chart_data["type"] == "bar":
            df_chart = pd.DataFrame({
                chart_data["dimension"]: chart_data["x"],
                chart_data["metric"]: chart_data["y"]
            })
            st.bar_chart(df_chart.set_index(chart_data["dimension"]))

        else:
            st.json(chart_data)

        # --------------------------------------------------
        # Explanation Section
        # --------------------------------------------------
        st.subheader("Explanation")
        st.write(result["explanation"])

        # --------------------------------------------------
        # Evidence Section
        # --------------------------------------------------
        st.subheader("Evidence")
        st.json(result["evidence"])

