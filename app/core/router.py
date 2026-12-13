from typing import Literal
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from app.config import settings
from app.core.rag_pipeline import get_indexed_filenames

# 1. Model (using settings.LLM_MODEL)
model = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model=settings.LLM_MODEL,
    temperature=0
)

# 2. Pydantic Schema
class RouteDecision(BaseModel):
    route: Literal["SQL", "RAG", "HYBRID"] = Field(description="Choose SQL, RAG, or HYBRID")
    reasoning: str = Field(description="Short reason for choosing this route")
    sql_subquery: str = Field(default="", description="Question for MySQL database if needed")
    rag_subquery: str = Field(default="", description="Question for PDF policies if needed")

# 3. PydanticOutputParser (Exact CampusX style)
parser = PydanticOutputParser(pydantic_object=RouteDecision)

def route_query(question: str) -> RouteDecision:
    available_docs = get_indexed_filenames()

    prompt = PromptTemplate(
        template="""
        You are an intelligent query router for ShopPulse.
        Decide whether the user's question needs:
        - SQL: data from MySQL tables (customers, orders, refund_requests)
        - RAG: rules from Policy PDFs ({available_docs})
        - HYBRID: both database records and policy rules

        User Question: {question}
        {format_instructions}
        """,
        input_variables=["question", "available_docs"],
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )

    chain = prompt | model | parser

    result = chain.invoke({
        "question": question,
        "available_docs": ", ".join(available_docs)
    })
    return result
