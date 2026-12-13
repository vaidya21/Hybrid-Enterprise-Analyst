# 🧠 ShopPulse Autonomous SQL + RAG Enterprise Analyst

An end-to-end **Hybrid AI Data & Policy Analyst** built with **FastAPI, MySQL (TiDB Cloud), LangChain (LCEL), ChromaDB, Groq LLMs, and Streamlit**. It dynamically routes natural language business questions across structured relational databases (`SQL`), unstructured company policy PDFs (`RAG`), or both simultaneously (`HYBRID`) with verifiable proof tabs.

---

## 🌐 Live Demo

* **Interactive Streamlit App:** 👉 **[Launch ShopPulse AI Analyst](https://hybrid-enterprise-analyst.streamlit.app)**
* **FastAPI Backend Health / Docs:** 👉 **[API Swagger Docs](https://hybrid-enterprise-analyst.onrender.com/docs)**

> **Note:** The FastAPI backend is hosted on Render's free tier, so the very first request after inactivity may take **\~30–40 seconds** to wake up the server. Subsequent queries execute in \~1–4 seconds.

---

## 🏗️ System Architecture

```text
User Query (Streamlit UI)
       │
       ▼
FastAPI Backend (/query)
       │
       ▼
Semantic Query Router (Groq LLM + PydanticOutputParser)
       ├──► GENERAL ──► Instant Welcome & Capabilities Guide
       ├──► SQL     ──► Self-Correcting Text-to-SQL Agent ──► MySQL / TiDB Cloud
       ├──► RAG     ──► Vector Retriever (FastEmbed + ChromaDB) ──► Policy PDFs
       └──► HYBRID  ──► Parallel Execution (MySQL Data + Policy PDFs)
                                    │
                                    ▼
                     Answer Synthesizer (LangChain LCEL)
                                    │
                                    ▼
         Explainable Response (Answer + SQL Proof + Policy Citations)
```

---

## ✨ Key Features

* **Intelligent Query Routing (`SQL` / `RAG` / `HYBRID` / `GENERAL`):** Uses LangChain Expression Language (`LCEL`) with `PydanticOutputParser` to classify user intent and decompose complex questions into targeted SQL and policy sub-queries.
* **Self-Correcting Text-to-SQL Agent:** Inspects live database schemas, generates strictly read-only `SELECT` queries with case-insensitive matching, blocks destructive SQL commands (`DROP`, `DELETE`, `UPDATE`, `INSERT`), and automatically retries if a syntax error occurs.
* **Policy RAG Pipeline with Citations:** Chunks and indexes e-commerce Return, Refund, and Shipping SLA policies into ChromaDB using lightweight `FastEmbed` (`BAAI/bge-small-en-v1.5`) embeddings and returns exact document + page citations.
* **3-Layer Document Upload Guardrails:** Protects the knowledge base via Admin PIN authentication, a 2 MB file-size cap, and an LLM policy-relevance classifier before indexing new PDFs.
* **Explainable Chat Interface:** Every response includes dedicated **📊 Answer**, **🗄️ Database Proof** (exact SQL query + interactive dataframe), and **📄 Policy Proof** tabs.

---

## 🛠️ Tech Stack

* **Backend:** Python, FastAPI, Uvicorn, Pydantic
* **AI & Orchestration:** LangChain (`LCEL`, `PromptTemplate`, `PydanticOutputParser`, `StrOutputParser`), Groq (`openai/gpt-oss-120b`)
* **Databases & Vector Store:** MySQL / TiDB Cloud (SQLAlchemy), ChromaDB, FastEmbed (`BAAI/bge-small-en-v1.5`)
* **Frontend:** Streamlit, Pandas

---

## 📂 Project Structure

```text
Hybrid-Enterprise-Analyst/
├── app/
│   ├── config.py              # Environment & settings loader
│   ├── main.py                # FastAPI endpoints & orchestration
│   ├── core/
│   │   ├── router.py          # Semantic query router (SQL/RAG/HYBRID/GENERAL)
│   │   ├── sql_agent.py       # Read-only Text-to-SQL with self-correction loop
│   │   ├── rag_pipeline.py    # PDF ingestion, upload guardrails & retrieval
│   │   └── synthesizer.py     # Final response generator
│   └── db/
│       └── mysql_conn.py      # SQLAlchemy connection & schema inspector
├── data/
│   ├── docs/                  # Core Return, Refund & Shipping SLA PDFs
│   └── seed_db.sql            # Database schema & sample records (18 customers, 25 orders, 15 refunds)
├── frontend/
│   └── streamlit_app.py       # Chat UI with proof tabs & admin sidebar
├── .env.example               # Environment variable template
├── requirements.txt           # Lightweight production dependencies
└── README.md
```

---

## 💻 Run Locally

1. **Clone the repository:**

   ```bash
   git clone https://github.com/vaidya21/Hybrid-Enterprise-Analyst.git
   cd Hybrid-Enterprise-Analyst
   ```

2. **Create a virtual environment & install dependencies:**

   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set up MySQL Database:** Run `data/seed_db.sql` in MySQL Workbench (or TiDB Cloud) to create the `shoppulse_ops` database and seed sample records.

4. **Configure Environment Variables:** Copy `.env.example` to `.env` and fill in your `GROQ_API_KEY`, MySQL credentials, and `ADMIN_PIN`.

5. **Start Backend & Frontend (in two terminals):**

   ```bash
   # Terminal 1: FastAPI Backend
   uvicorn app.main:app --reload
   
   # Terminal 2: Streamlit Frontend
   streamlit run frontend/streamlit_app.py
   ```
