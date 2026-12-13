# ShopPulse Autonomous SQL + RAG Analyst

An end-to-end Hybrid AI Enterprise Analyst built with **FastAPI, MySQL, LangChain (LCEL), ChromaDB, Groq LLMs, and Streamlit**.

## Features
- **Semantic Query Router:** Routes queries to SQL, RAG, HYBRID, or GENERAL.
- **Self-Correcting Text-to-SQL:** Generates read-only SELECT queries against MySQL with automatic error recovery.
- **Policy RAG Pipeline:** Retrieves company return, refund, and shipping rules from PDFs with citations.
- **Explainable UI:** Interactive Streamlit chat interface with Answer, Database Proof, and Policy Proof tabs.

## How to Run Locally
1. Create a virtual environment and install dependencies:
   pip install -r requirements.txt
2. Rename .env.example to .env and add your Groq API key and MySQL password.
3. Run FastAPI backend:
   uvicorn app.main:app --reload
4. Run Streamlit frontend:
   streamlit run frontend/streamlit_app.py
