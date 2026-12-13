import streamlit as st
import requests
import pandas as pd

API_URL = st.secrets.get("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="ShopPulse AI Analyst",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "messages" not in st.session_state:
    st.session_state["messages"] = []

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.title("🧠 ShopPulse AI")
    st.caption("Smart Data & Policy Assistant")
    st.divider()

    # 1. Knowledge Base Status
    st.subheader("📚 Active Policy Files")
    try:
        res = requests.get(f"{API_URL}/docs-list", timeout=10)
        if res.status_code == 200:
            for item in res.json().get("files", []):
                icon = "🔒" if "Core" in item["type"] else "📄"
                st.markdown(f"{icon} `{item['name']}`")
        else:
            st.warning("Could not load files.")
    except Exception:
        st.error("Backend server is offline.")

    st.divider()

    # 2. Admin Upload Section
    with st.expander("🛡️ Add / Reset Policy PDF"):
        pin = st.text_input("Admin PIN", type="password", placeholder="Enter PIN")
        pdf_file = st.file_uploader("Upload Policy PDF (Max 2 MB)", type=["pdf"])

        c1, c2 = st.columns(2)
        with c1:
            if st.button("Upload", use_container_width=True):
                if pdf_file is None:
                    st.warning("Select a PDF first.")
                else:
                    files = {"file": (pdf_file.name, pdf_file.getvalue(), "application/pdf")}
                    headers = {"x-admin-pin": pin}
                    r = requests.post(f"{API_URL}/upload-pdf", files=files, headers=headers, timeout=60)
                    if r.status_code == 200:
                        st.success("Added!")
                        st.rerun()
                    else:
                        st.error(r.json().get("detail", "Failed"))
        with c2:
            if st.button("Reset", use_container_width=True):
                headers = {"x-admin-pin": pin}
                r = requests.post(f"{API_URL}/reset-docs", headers=headers, timeout=60)
                if r.status_code == 200:
                    st.success("Reset done!")
                    st.rerun()
                else:
                    st.error(r.json().get("detail", "Failed"))

    st.divider()

    # 3. Clear Chat Button
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()

# ---------------- MAIN HEADER ----------------
st.markdown("## 🧠 ShopPulse Smart Data & Policy Assistant")
st.caption("Ask any question about **customers, orders, refunds (MySQL)** or **company rules (Policy PDFs)** in simple English.")

st.markdown("**💡 Click a sample question to test:**")
q_col1, q_col2 = st.columns(2)

sample_questions = [
    ("💰 Sales by Customer Type", "How much money did we make from delivered orders for each customer type?"),
    ("📦 Return & Fee Rules", "How many days do customers get to return an item, and what is the extra fee for electronics?"),
    ("🚨 Refund Rule Violations", "Which pending refund requests break our return rules based on customer type and days passed?"),
    ("🚚 Late Delivery Vouchers", "Which delivered orders arrived late as per our shipping rules, and how much total voucher money do we owe them?")
]

clicked_sample = None
with q_col1:
    if st.button(f"{sample_questions[0][0]}: {sample_questions[0][1]}", use_container_width=True):
        clicked_sample = sample_questions[0][1]
    if st.button(f"{sample_questions[2][0]}: {sample_questions[2][1]}", use_container_width=True):
        clicked_sample = sample_questions[2][1]

with q_col2:
    if st.button(f"{sample_questions[1][0]}: {sample_questions[1][1]}", use_container_width=True):
        clicked_sample = sample_questions[1][1]
    if st.button(f"{sample_questions[3][0]}: {sample_questions[3][1]}", use_container_width=True):
        clicked_sample = sample_questions[3][1]

st.divider()

# ---------------- DISPLAY CHAT HISTORY ----------------
for idx, msg in enumerate(st.session_state["messages"]):
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            data = msg["data"]
            route_map = {
                "SQL": "🗄️ Checked Database Only",
                "RAG": "📄 Checked Policy PDFs Only",
                "HYBRID": "⚡ Checked Both Database & Policy PDFs",
                "GENERAL": "💬 General Assistant"
            }
            badge = route_map.get(data["route_used"], data["route_used"])
            st.caption(f"**{badge}** • ⏱️ {data['latency_ms']} ms")

            tab1, tab2, tab3 = st.tabs(["📊 Answer", "🗄️ Database Proof", "📄 Policy Proof"])

            with tab1:
                st.markdown(data["answer"])

            with tab2:
                if data.get("generated_sql"):
                    st.code(data["generated_sql"], language="sql")
                    if data.get("sql_result_preview"):
                        df = pd.DataFrame(data["sql_result_preview"])
                        st.dataframe(df, use_container_width=True)
                else:
                    st.info("Database was not needed for this question.")

            with tab3:
                if data.get("doc_citations"):
                    for c in data["doc_citations"]:
                        st.write(f"• {c}")
                else:
                    st.info("Policy PDFs were not needed for this question.")

# ---------------- CHAT INPUT AT BOTTOM ----------------
typed_question = st.chat_input("Ask a question about orders, refunds, or company rules...")
final_question = clicked_sample or typed_question

if final_question:
    st.session_state["messages"].append({"role": "user", "content": final_question})
    with st.chat_message("user"):
        st.markdown(final_question)

    with st.chat_message("assistant"):
        with st.status("Thinking & checking sources...", expanded=True) as status:
            st.write("🔍 Understanding your question...")
            try:
                response = requests.post(
                    f"{API_URL}/query",
                    json={"question": final_question},
                    timeout=120
                )
                if response.status_code != 200:
                    status.update(label="Error occurred", state="error")
                    st.error(response.json().get("detail", "Something went wrong."))
                else:
                    data = response.json()
                    status.update(label="Done!", state="complete", expanded=False)
                    st.session_state["messages"].append({"role": "assistant", "data": data})
                    st.rerun()
            except Exception as e:
                status.update(label="Connection failed", state="error")
                st.error(f"Could not connect to backend: {e}")
