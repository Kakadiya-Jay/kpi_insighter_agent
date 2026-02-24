# app/schemas/request_schema.py

from pydantic import BaseModel


class VisualQueryRequest(BaseModel):
    query: str