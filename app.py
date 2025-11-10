import os
from dotenv import load_dotenv, find_dotenv

# Try to find and load a .env file. If not found, fall back to .env.example for dev convenience.
loaded_path = None
dotenv_path = find_dotenv(raise_error_if_not_found=False)
if dotenv_path:
    load_dotenv(dotenv_path)
    loaded_path = dotenv_path
else:
    # fallback to .env.example in project root
    example_path = os.path.join(os.path.dirname(__file__), ".env.example")
    if os.path.exists(example_path):
        load_dotenv(example_path)
        loaded_path = example_path


import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Personal AI Assistant", layout="wide")
st.title("Personal AI Assistant")

st.markdown("A minimal chat UI. Upload files or ask questions.\n\nThis runs in a stub mode if OpenAI/Pinecone aren't configured yet.")

# Show a small diagnostics panel about environment and chain
OPENAI_PRESENT = bool(os.getenv("OPENAI_API_KEY"))
PINECONE_PRESENT = bool(os.getenv("PINECONE_API_KEY") and os.getenv("PINECONE_ENV"))

with st.sidebar:
    st.subheader("Status")
    st.write(f"Loaded env file: {loaded_path if loaded_path else 'none'}")
    st.write(f"OpenAI key: {'found' if OPENAI_PRESENT else 'missing'}")
    st.write(f"Pinecone key: {'found' if PINECONE_PRESENT else 'missing'}")
    st.write("Chain: " + (st.session_state.get("chain_type", "unknown")))



def get_chain():
    """Return a chain-like callable. If real APIs are configured, the chain will attempt to use them.
    Otherwise returns a simple mock that answers with a helpful message.
    """
    OPENAI = os.getenv("OPENAI_API_KEY")
    PINECONE = os.getenv("PINECONE_API_KEY")
    if OPENAI and PINECONE:
        try:
            # Lazy import heavy libs so app can start even if packages are missing
            from backend.llm_manager import build_qa_chain
            chain = build_qa_chain()
            if chain:
                # annotate chain type for UI
                try:
                    st.session_state["chain_type"] = chain.__class__.__name__
                except Exception:
                    st.session_state["chain_type"] = str(type(chain))
                return chain
        except Exception as e:
            st.error(f"Warning: error while creating real chain: {e}")

    # fallback mock chain
    class MockChain:
        def __call__(self, inputs):
            q = inputs.get("question") if isinstance(inputs, dict) else str(inputs)
            return {
                "answer": f"(Stub) I received your question: '{q}'. Configure OPENAI_API_KEY and PINECONE_API_KEY to enable full behavior.",
                "source_documents": [],
            }

    # ensure UI shows MockChain if used
    try:
        st.session_state["chain_type"] = "MockChain"
    except Exception:
        pass

    return MockChain()


if "chain" not in st.session_state:
    st.session_state.chain = get_chain()
if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Actions")
    uploaded = st.file_uploader("Upload a document to ingest", type=["pdf","txt","docx"], accept_multiple_files=False)
    if uploaded is not None:
        # save file locally and show note — ingestion code in backend/ingestion.py
        import shutil
        out_dir = os.path.join(os.getcwd(), "data", "ingested")
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{uploaded.name}")
        with open(out_path, "wb") as f:
            shutil.copyfileobj(uploaded, f)
        st.success(f"Saved uploaded file to {out_path}. You can ingest it using the ingestion utilities.")

    st.markdown("---")
    st.markdown("Tip: set your API keys in `.env` if you want full functionality.")


query = st.text_input("Ask anything", key="query_input")
if st.button("Send") and query:
    chain = st.session_state.chain
    try:
        res = chain({"question": query, "chat_history": st.session_state.history})
        answer = res.get("answer") if isinstance(res, dict) else str(res)
        st.session_state.history.append((query, answer))
    except Exception as e:
        st.error(f"Error while running chain: {e}")

for user_q, assistant_a in st.session_state.history[::-1]:
    st.markdown(f"**You:** {user_q}")
    st.markdown(f"**Assistant:** {assistant_a}")
