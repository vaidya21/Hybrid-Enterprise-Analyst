import os
import time
import shutil
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, UploadFile, File, Header
from pydantic import BaseModel, Field

from app.config import settings
from app.core.router import route_query
from app.core.sql_agent import run_text_to_sql
from app.core.rag_pipeline import (
    DOCS_DIR,
    CORE_DOCS,
    ingest_documents,
    retrieve_policy_context,
    get_indexed_filenames,
    is_valid_policy_pdf,
)
from app.core.synthesizer import synthesize_answer

MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 MB limit

@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs(DOCS_DIR, exist_ok=True)
    chunks_count = ingest_documents()
    print(f"ChromaDB ready with {chunks_count} policy chunks.")
    yield

app = FastAPI(
    title="ShopPulse Autonomous SQL + RAG Analyst",
    lifespan=lifespan
)

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, description="User business question")

class QueryResponse(BaseModel):
    question: str
    route_used: str
    routing_reasoning: str
    generated_sql: Optional[str] = None
    sql_result_preview: Optional[List[Dict[str, Any]]] = None
    doc_citations: List[str] = []
    answer: str
    latency_ms: int

def check_admin_pin(pin: Optional[str]):
    if pin != settings.ADMIN_PIN:
        raise HTTPException(status_code=401, detail="Invalid Admin PIN!")

@app.get("/health")
def health_check():
    return {"status": "ok", "indexed_docs": get_indexed_filenames()}

@app.get("/docs-list")
def list_documents():
    files_info = []
    for filename in get_indexed_filenames():
        doc_type = "Core Policy" if filename in CORE_DOCS else "Uploaded Policy"
        files_info.append({"name": filename, "type": doc_type})
    return {"files": files_info}

@app.post("/upload-pdf")
async def upload_policy_pdf(
    file: UploadFile = File(...),
    x_admin_pin: Optional[str] = Header(default=None)
):
    check_admin_pin(x_admin_pin)

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    safe_name = os.path.basename(file.filename)
    if safe_name in CORE_DOCS:
        raise HTTPException(status_code=400, detail="Core policy files cannot be overwritten.")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large! Max size is 2 MB.")

    temp_path = os.path.join(DOCS_DIR, f"temp_{safe_name}")
    final_path = os.path.join(DOCS_DIR, safe_name)

    with open(temp_path, "wb") as f:
        f.write(content)

    if not is_valid_policy_pdf(temp_path):
        os.remove(temp_path)
        raise HTTPException(status_code=400, detail="Rejected: This PDF is not an e-commerce policy.")

    shutil.move(temp_path, final_path)
    total_chunks = ingest_documents()
    return {"message": f"Uploaded {safe_name}", "chunks_indexed": total_chunks}

@app.post("/reset-docs")
def reset_documents(x_admin_pin: Optional[str] = Header(default=None)):
    check_admin_pin(x_admin_pin)

    for filename in get_indexed_filenames():
        if filename not in CORE_DOCS:
            os.remove(os.path.join(DOCS_DIR, filename))

    total_chunks = ingest_documents()
    return {"message": "Reset to core policies", "chunks_indexed": total_chunks}

@app.post("/query", response_model=QueryResponse)
def analyze_query(request: QueryRequest):
    start_time = time.time()

    try:
        decision = route_query(request.question)

        # Fast friendly reply for greetings & general help
        if decision.route == "GENERAL":
            welcome_reply = (
                "Hello! 👋 I am the **ShopPulse Smart Data & Policy Assistant**.\n\n"
                "You can ask me questions in simple English about:\n"
                "- **Orders, Customers & Refunds** (e.g., *Total sales by Gold customers*, *Pending refund requests*)\n"
                "- **Company Rules & Policies** (e.g., *Return window days*, *Late delivery compensation vouchers*)\n"
                "- **Rule Checks** (e.g., *Which refund requests violate our return policy?*)"
            )
            time_taken = int((time.time() - start_time) * 1000)
            return QueryResponse(
                question=request.question,
                route_used="GENERAL",
                routing_reasoning=decision.reasoning,
                answer=welcome_reply,
                latency_ms=time_taken
            )        

        sql_query = None
        sql_rows = None
        rag_context = ""
        citations = []

        if decision.route in ["SQL", "HYBRID"]:
            sub_q = decision.sql_subquery or request.question
            sql_query, sql_rows = run_text_to_sql(sub_q)

        if decision.route in ["RAG", "HYBRID"]:
            sub_q = decision.rag_subquery or request.question
            rag_context, citations = retrieve_policy_context(sub_q)

        final_answer = synthesize_answer(
            question=request.question,
            route=decision.route,
            sql_query=sql_query,
            sql_rows=sql_rows,
            rag_context=rag_context
        )

        time_taken = int((time.time() - start_time) * 1000)

        return QueryResponse(
            question=request.question,
            route_used=decision.route,
            routing_reasoning=decision.reasoning,
            generated_sql=sql_query,
            sql_result_preview=sql_rows,
            doc_citations=citations,
            answer=final_answer,
            latency_ms=time_taken
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


