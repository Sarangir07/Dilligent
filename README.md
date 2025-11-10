# Personal AI Assistant (Python + LangChain + Pinecone + OpenAI)

This repository is a starter project for a personal AI assistant built with Python, LangChain, Pinecone and OpenAI. It provides a minimal Streamlit chat UI, document ingestion stubs, and a small backend structure you can extend.

Getting started
1. Create and activate a virtual environment (PowerShell):

```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and fill in your keys (OpenAI, Pinecone):

```powershell
copy .env.example .env
# then edit .env in your editor
```

3. Run the Streamlit app:

```powershell
streamlit run app.py
```

Notes
- The code includes safe fallbacks so you can run the UI without API keys. When API keys are present the app will attempt to use them.
- See `backend/` for ingestion and LLM wiring.
