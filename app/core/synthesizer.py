import json
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.config import settings

model = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model=settings.LLM_MODEL,
    temperature=0.1
)

prompt = PromptTemplate(
    template="""
    You are a helpful assistant at ShopPulse India.
    Answer the user's question in very simple, clear, everyday English that anyone can easily understand.
    Use ONLY the database data and policy rules given below.
    
    Formatting Rules:
     - All money amounts are in Indian Rupees (INR / ₹). Always write ₹, never $.
     - NEVER use HTML tags like <br>.
     - Use clean bullet points for summaries and rules. Use a Markdown table ONLY when comparing rows of database records.

    User Question: {question}
    Source Used: {route}

    Database Query: {sql_query}
    Database Data:
    {sql_rows}

    Policy Rules:
    {rag_context}

    Write a short, easy-to-read answer using simple bullet points or a clean table:
    """,
    input_variables=["question", "route", "sql_query", "sql_rows", "rag_context"]
)

synthesizer_chain = prompt | model | StrOutputParser()

def synthesize_answer(question: str, route: str, sql_query=None, sql_rows=None, rag_context=""):
    rows_text = json.dumps(sql_rows, indent=2) if sql_rows else "No database data used."
    policy_text = rag_context if rag_context else "No policy files used."

    return synthesizer_chain.invoke({
        "question": question,
        "route": route,
        "sql_query": sql_query or "None",
        "sql_rows": rows_text,
        "rag_context": policy_text
    })
