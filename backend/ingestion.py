"""Ingestion helpers for documents.

This file provides a small, safe ingestion function you can replace with
LangChain loaders (PyPDFLoader, Unstructured, etc.) when you're ready.
"""
import os
from typing import Dict


def ingest_file(path: str, namespace: str = None) -> Dict:
    """Basic ingestion stub.

    - If advanced libraries are installed, you can extend this function to split
      documents, create embeddings, and upsert into Pinecone.
    - For now, the function stores a minimal metadata entry and returns it.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    # Create a metadata record and return it. Replace with real ingestion logic later.
    meta = {
        "source": path,
        "namespace": namespace,
        "ingested_at": os.path.getmtime(path),
    }
    return meta
