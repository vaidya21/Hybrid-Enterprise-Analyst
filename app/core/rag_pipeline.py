import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.config import settings

DOCS_DIR = settings.DOCS_DIR
CHROMA_DIR = settings.CHROMA_PERSIST_DIR
CORE_DOCS = {"Return_and_Refund_Policy.pdf", "Shipping_SLA_Policy.pdf"}

# 1. Embeddings & Vector Store
embeddings = FastEmbedEmbeddings(model_name="BAAI/bge-small-en-v1.5")

vectorstore = Chroma(
    collection_name="shoppulse_policies",
    embedding_function=embeddings,
    persist_directory=CHROMA_DIR
)

# 2. Gatekeeper LLM Chain
guard_model = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model=settings.LLM_MODEL,
    temperature=0
)
guard_prompt = PromptTemplate(
    template="Is the following document text a valid e-commerce company policy (returns, refunds, shipping, warranty, SLA)? Answer ONLY YES or NO.\n\nText:\n{sample_text}",
    input_variables=["sample_text"]
)
guard_chain = guard_prompt | guard_model | StrOutputParser()

def is_valid_policy_pdf(pdf_path: str) -> bool:
    loader = PyPDFLoader(pdf_path)
    pages = loader.load()
    sample_text = "\n".join([p.page_content for p in pages[:2]])[:2000]
    verdict = guard_chain.invoke({"sample_text": sample_text}).strip().upper()
    return "YES" in verdict

def get_indexed_filenames():
    if not os.path.exists(DOCS_DIR):
        return []
    return sorted([f for f in os.listdir(DOCS_DIR) if f.endswith(".pdf")])

# 3. Document Loading & Splitting
def ingest_documents():
    existing = vectorstore.get()
    if existing and existing.get("ids"):
        vectorstore.delete(ids=existing["ids"])

    all_docs = []
    for filename in get_indexed_filenames():
        filepath = os.path.join(DOCS_DIR, filename)
        loader = PyPDFLoader(filepath)
        docs = loader.load()
        for doc in docs:
            doc.metadata["source"] = filename
        all_docs.extend(docs)

    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100)
    chunks = splitter.split_documents(all_docs)

    if chunks:
        vectorstore.add_documents(chunks)

    return len(chunks)

# 4. Retriever
def retrieve_policy_context(query: str, k: int = 4):
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    docs = retriever.invoke(query)

    context_list = []
    citations = set()

    for doc in docs:
        src = doc.metadata.get("source", "Policy")
        page = doc.metadata.get("page", 0) + 1
        citations.add(f"{src} (Page {page})")
        context_list.append(f"[{src} - Page {page}]:\n{doc.page_content}")

    return "\n\n".join(context_list), sorted(list(citations))
