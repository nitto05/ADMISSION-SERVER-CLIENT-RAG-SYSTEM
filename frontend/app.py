"""Streamlit UI for the Silicon University Admission RAG chatbot."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from backend.tcp_client import AdmissionTCPClient
from backend.chroma_store import collection_status

st.set_page_config(
    page_title="Silicon Admission Assistant",
    page_icon="🎓",
    layout="centered",
)

st.markdown("""
<style>
    .main .block-container {max-width: 900px; padding-top: 2rem;}
    .hero {padding: 1.2rem 1.4rem; border-radius: 16px;
           background: linear-gradient(120deg, #102b50, #245b83);
           color: white; margin-bottom: 1rem;}
    .hero h1 {margin: 0; color: white; font-size: 1.8rem;}
    .hero p {margin: .45rem 0 0 0; color: #e6eef7;}
    .small-muted {color: #6b7280; font-size: .85rem;}
</style>
""", unsafe_allow_html=True)


def close_tcp():
    client = st.session_state.get("tcp_client")
    if client:
        client.close()
    st.session_state.tcp_client = None


def get_tcp():
    client = st.session_state.get("tcp_client")
    if client is None:
        client = AdmissionTCPClient()
        st.session_state.tcp_client = client
    return client


if "messages" not in st.session_state:
    st.session_state.messages = []
if "tcp_client" not in st.session_state:
    st.session_state.tcp_client = None

with st.sidebar:
    st.title("🎓 Admission Assistant")
    st.caption("Silicon University · Bhubaneswar")
    status = collection_status()
    if status.get("ready"):
        st.success(f"Knowledge base ready · {status['count']} chunks")
    else:
        st.warning("Brochure not indexed yet")
        st.caption("Run the PDF ingestion command after adding the brochure.")
    st.divider()
    if st.button("＋ New conversation", use_container_width=True):
        close_tcp()  # a new TCP connection starts with fresh server-side history
        st.session_state.messages = []
        st.rerun()
    if st.button("Clear chat", use_container_width=True):
        close_tcp()
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.markdown("**Suggested questions**")
    suggestions = [
        "What are the eligibility criteria for B.Tech?",
        "Which documents are required for admission?",
        "What scholarships are mentioned in the brochure?",
        "Explain the admission process.",
    ]
    for question in suggestions:
        if st.button(question, use_container_width=True):
            st.session_state.pending_question = question
    st.divider()
    st.markdown("[Official Silicon University website](https://silicon.ac.in/)")
    st.caption("This assistant is informational. Confirm current details with official notices.")

st.markdown("""
<div class="hero">
  <h1>Silicon University Admission Assistant</h1>
  <p>Ask questions about courses, eligibility, admission procedures and information in the admission brochure.</p>
</div>
""", unsafe_allow_html=True)

if not st.session_state.messages:
    with st.chat_message("assistant"):
        st.markdown("Hello! 👋 I'm your admission information assistant. Ask me a question about Silicon University's admission brochure.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Brochure sources"):
                for source in message["sources"]:
                    st.caption(f"{source.get('source', 'Admission brochure')} · Page {source.get('page', '?')}")

pending = st.session_state.pop("pending_question", None)
user_prompt = st.chat_input("Ask an admission-related question...")
if pending:
    user_prompt = pending

if user_prompt:
    user_prompt = user_prompt.strip()
    if user_prompt:
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)
        with st.chat_message("assistant"):
            with st.spinner("Searching the brochure and preparing an answer..."):
                try:
                    client = get_tcp()
                    result = client.send(user_prompt)
                    answer = result.get("response", "Sorry, no response was returned.")
                    sources = result.get("sources", [])
                    st.markdown(answer)
                    if sources:
                        with st.expander("Brochure sources"):
                            for source in sources:
                                st.caption(f"{source.get('source', 'Admission brochure')} · Page {source.get('page', '?')}")
                    st.session_state.messages.append({
                        "role": "assistant", "content": answer, "sources": sources
                    })
                except (ConnectionError, OSError, TimeoutError, ValueError) as exc:
                    answer = ("I couldn't connect to the chatbot server. "
                              "Please check that the TCP server is running, then try again.\n\n"
                              f"Technical detail: `{exc}`")
                    st.error(answer)
                    close_tcp()
                    st.session_state.messages.append({"role": "assistant", "content": answer})
