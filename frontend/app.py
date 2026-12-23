"""Streamlit interface for the Advanced RAG Chatbot."""

import os
import uuid

import httpx
import streamlit as st


DEFAULT_API_URLS = (
    os.getenv("API_URL"),
    "http://127.0.0.1:8000",
    "http://localhost:8000",
)


def resolve_backend_url():
    cached_url = st.session_state.get("backend_url")
    candidates = [cached_url] if cached_url else []
    candidates.extend(url for url in DEFAULT_API_URLS if url and url not in candidates)

    for candidate in candidates:
        candidate = candidate.rstrip("/")
        try:
            response = httpx.get(f"{candidate}/api/v1/health", timeout=2)
            if response.status_code == 200:
                st.session_state.backend_url = candidate
                return candidate
        except httpx.RequestError:
            continue

    st.session_state.pop("backend_url", None)
    return None


API_URL = resolve_backend_url() or (
    os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
)

st.set_page_config(
    page_title="Advanced RAG Chatbot",
    page_icon="📄",
    layout="wide",
)

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

st.markdown(
    """
    <style>
      :root {
        --ink: #172033;
        --muted: #68708a;
        --violet: #6956d9;
        --violet-dark: #4d3bb1;
        --surface: rgba(255, 255, 255, 0.92);
      }
      .stApp {
        background:
          radial-gradient(circle at 90% 5%, rgba(129, 104, 229, 0.16), transparent 24rem),
          radial-gradient(circle at 10% 100%, rgba(72, 190, 170, 0.12), transparent 22rem),
          #f7f8fc;
        color: var(--ink);
      }
      [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #17152f 0%, #24204a 100%);
        border-right: 1px solid rgba(255,255,255,0.08);
      }
      [data-testid="stSidebar"] * { color: #f7f7ff; }
      [data-testid="stSidebar"] [data-testid="stFileUploader"] {
        background: rgba(255,255,255,0.08);
        border: 1px dashed rgba(255,255,255,0.28);
        border-radius: 16px;
        padding: 12px;
      }
      [data-testid="stSidebar"] .stButton button,
      [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] button {
        background: rgba(255,255,255,0.10);
        border: 1px solid rgba(255,255,255,0.16);
        color: white;
        border-radius: 12px;
      }
      .hero {
        background: linear-gradient(135deg, #6253cf 0%, #8771dc 58%, #a28adf 100%);
        border-radius: 22px;
        padding: 26px 30px;
        color: white;
        box-shadow: 0 16px 40px rgba(79, 61, 164, 0.18);
        margin-bottom: 18px;
      }
      .hero h1 {
        color: white !important;
        margin: 0;
        font-size: 32px;
        letter-spacing: -0.03em;
      }
      .hero p {
        margin: 6px 0 0;
        color: rgba(255,255,255,0.82);
        font-size: 15px;
      }
      [data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid #ececf5;
        border-radius: 16px;
        padding: 16px 18px;
        box-shadow: 0 7px 22px rgba(32, 38, 74, 0.05);
      }
      [data-testid="stMetricLabel"] { color: var(--muted); }
      [data-testid="stChatMessage"] {
        background: rgba(255,255,255,0.78);
        border: 1px solid #ececf4;
        border-radius: 18px;
        margin-bottom: 10px;
      }
      [data-testid="stChatInput"] {
        border-radius: 18px;
        border: 1px solid #ddddea;
        box-shadow: 0 10px 30px rgba(42, 47, 88, 0.08);
      }
      .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        border-radius: 999px;
        padding: 7px 12px;
        font-size: 13px;
        font-weight: 700;
        background: rgba(45, 180, 137, 0.12);
        color: #176d55;
      }
      .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #30bd8b;
        box-shadow: 0 0 0 4px rgba(48,189,139,0.12);
      }
      .prompt-card {
        background: white;
        border: 1px solid #ececf4;
        border-radius: 16px;
        padding: 14px 16px;
        color: #4d5571;
        font-size: 14px;
      }
      .section-label {
        color: #777e96;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin: 8px 0;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def api_get(path: str):
    last_error = None
    candidates = [API_URL]
    candidates.extend(url for url in DEFAULT_API_URLS if url and url not in candidates)

    for candidate in candidates:
        base_url = candidate.rstrip("/")
        try:
            response = httpx.get(f"{base_url}{path}", timeout=5)
            response.raise_for_status()
            st.session_state.backend_url = base_url
            return response.json(), None
        except httpx.RequestError as exc:
            last_error = exc
            continue
        except httpx.HTTPStatusError as exc:
            return None, exc.response.text

    st.session_state.pop("backend_url", None)
    return None, f"Cannot connect to FastAPI at 127.0.0.1:8000. ({last_error.__class__.__name__ if last_error else 'Request failed'})"


def api_post(path: str, **kwargs):
    last_error = None
    candidates = [API_URL]
    candidates.extend(url for url in DEFAULT_API_URLS if url and url not in candidates)

    for candidate in candidates:
        base_url = candidate.rstrip("/")
        try:
            response = httpx.post(
                f"{base_url}{path}",
                timeout=kwargs.pop("timeout", 180),
                **kwargs,
            )
            response.raise_for_status()
            st.session_state.backend_url = base_url
            return response.json(), None
        except httpx.RequestError as exc:
            last_error = exc
            continue
        except httpx.HTTPStatusError as exc:
            try:
                detail = exc.response.json().get("detail", "Request failed.")
                return None, str(detail)
            except Exception:
                return None, exc.response.text

    st.session_state.pop("backend_url", None)
    if isinstance(last_error, httpx.TimeoutException):
        return None, "The answer is taking longer than expected. Ollama may be starting; please retry."
    return None, "Cannot connect to FastAPI at 127.0.0.1:8000. Confirm the backend process is running."


with st.sidebar:
    st.markdown(
        "<div style='padding:8px 2px 4px'><div style='font-size:22px;font-weight:800;'>📄 DocuMind</div>"
        "<div style='opacity:.68;font-size:13px;margin-top:4px;'>Intelligent PDF workspace</div></div>",
        unsafe_allow_html=True,
    )
    st.divider()
    if st.session_state.get("backend_url"):
        st.markdown(
            "<div class='status-pill'><span class='status-dot'></span>Backend connected</div>",
            unsafe_allow_html=True,
        )
    else:
        st.error("FastAPI is unavailable on port 8000.")
        if st.button("Retry backend connection", use_container_width=True):
            st.rerun()

    uploaded_file = st.file_uploader(
        "Add a PDF",
        type=["pdf"],
        accept_multiple_files=False,
    )
    if uploaded_file is not None:
        if st.button("Process document", use_container_width=True):
            with st.spinner("Processing PDF and indexing chunks..."):
                try:
                    upload_error = None
                    upload_success = False
                    upload_candidates = [API_URL]
                    upload_candidates.extend(
                        url for url in DEFAULT_API_URLS
                        if url and url not in upload_candidates
                    )
                    for candidate in upload_candidates:
                        try:
                            response = httpx.post(
                                f"{candidate.rstrip('/')}/api/v1/documents/upload",
                                files={
                                    "file": (
                                        uploaded_file.name,
                                        uploaded_file.getvalue(),
                                        "application/pdf",
                                    )
                                },
                                timeout=180,
                            )
                            response.raise_for_status()
                            st.session_state.backend_url = candidate.rstrip("/")
                            upload_success = True
                            break
                        except httpx.RequestError as exc:
                            upload_error = exc
                        except httpx.HTTPStatusError as exc:
                            try:
                                st.error(exc.response.json().get("detail", "Upload failed."))
                            except Exception:
                                st.error("Upload failed.")
                            break
                    if not upload_success:
                        if upload_error:
                            st.error("Cannot connect to FastAPI on port 8000.")
                        st.stop()
                    st.balloons()
                    st.success(f"{uploaded_file.name} is ready.")
                    st.rerun()
                except httpx.RequestError:
                    st.error("Cannot connect to the backend.")
                except httpx.HTTPStatusError as exc:
                    try:
                        st.error(exc.response.json().get("detail", "Upload failed."))
                    except Exception:
                        st.error("Upload failed.")

    st.subheader("Uploaded documents")
    document_data, document_error = api_get("/api/v1/documents")
    if document_error:
        st.warning(document_error)
    elif document_data:
        documents = document_data.get("documents", [])
        if not documents:
            st.caption("No documents uploaded.")
        for document in documents:
            col1, col2 = st.columns([4, 1])
            col1.write(
                f"**{document['filename']}**\n"
                f"{document['chunk_count']} chunks"
            )
            if col2.button("🗑", key=f"delete_{document['document_id']}"):
                try:
                    response = httpx.delete(
                        f"{API_URL}/api/v1/documents/{document['document_id']}",
                        timeout=30,
                    )
                    response.raise_for_status()
                    st.success("Document deleted.")
                    st.rerun()
                except httpx.HTTPError:
                    st.error("Could not delete the document.")

    st.divider()
    if st.button("Clear conversation", use_container_width=True):
        try:
            httpx.delete(
                f"{API_URL}/api/v1/sessions/{st.session_state.session_id}",
                timeout=10,
            )
        except httpx.RequestError:
            pass
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()


st.markdown(
    """
    <div class="hero">
      <h1>Ask your documents</h1>
      <p>Explore PDFs with grounded answers and page-level citations.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
metrics, metrics_error = api_get("/api/v1/metrics")
health, health_error = api_get("/api/v1/health")

column1, column2, column3, column4 = st.columns(4)
with column1:
    st.metric("Uploaded PDFs", metrics.get("document_count", 0) if metrics else 0)
with column2:
    st.metric("Indexed chunks", metrics.get("chunk_count", 0) if metrics else 0)
with column3:
    vector_status = (
        health.get("vector_database", {}).get("status", "unknown")
        if health
        else "unavailable"
    )
    st.metric("Vector database", vector_status)
with column4:
    llm_status = (
        "connected"
        if health and health.get("llm", {}).get("available")
        else "unavailable"
    )
    st.metric("LLM", llm_status)

st.divider()

if not st.session_state.messages:
    st.markdown('<div class="section-label">Try asking</div>', unsafe_allow_html=True)
    prompt_columns = st.columns(3)
    prompts = (
        "Summarize the key ideas",
        "What are the main conclusions?",
        "Find the most important details",
    )
    for column, prompt in zip(prompt_columns, prompts):
        if column.button(prompt, use_container_width=True):
            st.session_state.pending_question = prompt
            st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("sources"):
            with st.expander("Source citations"):
                for index, source in enumerate(message["sources"], start=1):
                    st.markdown(
                        f"**{index}. {source['filename']} – Page {source['page_number']}**"
                    )
                    st.caption(source["snippet"])

question = st.session_state.pending_question
if question:
    st.session_state.pending_question = None
else:
    question = st.chat_input("Ask a question about your PDFs")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving context and generating answer..."):
            result, error = api_post(
                "/api/v1/chat",
                json={
                    "question": question,
                    "session_id": st.session_state.session_id,
                },
            )
        if error:
            st.error(error)
            st.session_state.messages.append(
                {"role": "assistant", "content": error, "sources": []}
            )
        else:
            st.markdown(result["answer"])
            sources = result.get("sources", [])
            if sources:
                with st.expander("Source citations"):
                    for index, source in enumerate(sources, start=1):
                        st.markdown(
                            f"**{index}. {source['filename']} – Page {source['page_number']}**"
                        )
                        st.caption(source["snippet"])
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": sources,
                }
            )
