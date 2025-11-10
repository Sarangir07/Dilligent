import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENV = os.getenv("PINECONE_ENV")
PINECONE_INDEX = os.getenv("PINECONE_INDEX", "personal-assistant-index")

def have_openai():
    return bool(OPENAI_API_KEY)

def have_pinecone():
    return bool(PINECONE_API_KEY and PINECONE_ENV)
