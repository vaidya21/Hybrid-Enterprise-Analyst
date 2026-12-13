from pydantic import BaseModel, Field
from typing import Literal, Optional, List, Any, Dict

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, description="Natural language business question")

class RouteDecision(BaseModel):
    route: Literal["SQL", "DOCS", "HYBRID"] = Field(
        ..., description="Choose SQL for DB metrics, DOCS for policy rules, HYBRID for both."
    )
    reasoning: str = Field(..., description="Brief explanation of why this route was chosen.")
    sql_subquery: Optional[str] = Field(
        None, description="Specific data query to run against MySQL if route is SQL or HYBRID."
    )
    doc_subquery: Optional[str] = Field(
        None, description="Specific policy lookup query if route is DOCS or HYBRID."
    )

class AnalystResponse(BaseModel):
    answer: str
    route_used: str
    routing_reasoning: str
    generated_sql: Optional[str] = None
    sql_result_preview: Optional[List[Dict[str, Any]]] = None
    doc_citations: Optional[List[str]] = None
    latency_ms: float
