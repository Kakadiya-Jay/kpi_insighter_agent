import os
import pandas as pd
import numpy as np
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

clean_df_finance = pd.read_csv('dataset/clean_saas_sales_kpi_data.csv')
clean_df_finance = clean_df_finance.drop(['Unnamed: 0'], axis=1)
print(clean_df_finance.head())

API_KEY = os.getenv("API_KEY")
client = Groq(api_key=API_KEY)
MODEL_NAME = "openai/gpt-oss-120b"
print("Groq client successfully initialized")

user_prompt = input("Enter your query here:")

visual_engine = VisualGenerator()
visual_response = visual_engine.generate_visual_based_on_requirement(cleaned_df=clean_df_finance, user_prompt=user_prompt, client=client, model_name=MODEL_NAME)
for key, value in visual_response.items():
    print(f"{key}: \n\t|- {value} \n")