"""Small wrapper for Pinecone vector store initialization (stubbed).

This module will initialize Pinecone when API keys are present. For now it
exposes a helper you can call from ingestion or LLM manager code paths.
"""
from typing import Optional
import os


def initialize_pinecone() -> Optional[object]:
    try:
        import pinecone
        api_key = os.getenv("PINECONE_API_KEY")
        env = os.getenv("PINECONE_ENV")
        if not api_key or not env:
            return None
        pinecone.init(api_key=api_key, environment=env)
        index_name = os.getenv("PINECONE_INDEX", "personal-assistant-index")
        if index_name not in pinecone.list_indexes():
            # default dimension is 1536 for OpenAI embeddings; adjust as needed
            pinecone.create_index(index_name, dimension=1536)
        return pinecone.Index(index_name)
    except Exception:
        return None
