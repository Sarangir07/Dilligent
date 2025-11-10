"""LLM manager that creates a QA chain (or returns a stub when dependencies/keys are missing).

This file uses lazy imports to allow the app to start even when heavy dependencies
are not installed. When the environment variables `OPENAI_API_KEY` and `PINECONE_API_KEY`
are configured and the required packages are available, `build_qa_chain` will try to
create a LangChain ConversationalRetrievalChain. Otherwise it returns a lightweight
MockChain that gives a helpful instruction message.
"""
from typing import Any
import os
from backend import config


class MockChain:
    def __call__(self, inputs: Any):
        q = inputs.get("question") if isinstance(inputs, dict) else str(inputs)
        return {
            "answer": (
                "(Stub) I received your question: '" + str(q) + "'. "
                "Set OPENAI_API_KEY and PINECONE_API_KEY in .env and install dependencies to enable full behavior."
            ),
            "source_documents": [],
        }


def build_qa_chain():
    """Attempt to build and return a ConversationalRetrievalChain.
    If prerequisites are missing, return a MockChain.
    """
    # If OpenAI isn't available at all, return MockChain
    if not config.have_openai():
        return MockChain()

    # If Pinecone is configured, attempt full RAG stack
    if config.have_pinecone():
        try:
            # Lazy imports so the module can be imported even if packages are missing
            from langchain.chains import ConversationalRetrievalChain
            from langchain.llms import OpenAI
            from langchain.embeddings import OpenAIEmbeddings
            from langchain.vectorstores import Pinecone
            import pinecone

            openai_key = os.getenv("OPENAI_API_KEY")
            emb = OpenAIEmbeddings(openai_api_key=openai_key)
            # initialize pinecone client
            pinecone.init(api_key=os.getenv("PINECONE_API_KEY"), environment=os.getenv("PINECONE_ENV"))
            index = pinecone.Index(os.getenv("PINECONE_INDEX"))

            vectorstore = Pinecone(index, embedding_function=emb.embed_query, text_key="text")
            retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
            llm = OpenAI(temperature=0.0, openai_api_key=openai_key)
            qa = ConversationalRetrievalChain.from_llm(llm, retriever, return_source_documents=True)
            return qa
        except Exception:
            # If anything goes wrong with full stack, fallback to OpenAI-only below
            pass

    # If we reach here, OpenAI key is present but Pinecone isn't or failed to initialize.
    # Provide a lightweight OpenAI-only conversational wrapper.
    try:
        from langchain.llms import OpenAI

        class OpenAIOnlyChain:
            def __init__(self, openai_key: str):
                self.openai_key = openai_key
                try:
                    self.llm = OpenAI(temperature=0.2, openai_api_key=openai_key)
                except Exception:
                    self.llm = None

            def __call__(self, inputs: Any):
                q = inputs.get("question") if isinstance(inputs, dict) else str(inputs)
                chat_history = inputs.get("chat_history", [])
                # Build a simple prompt including a short history
                history_text = "\n".join([f"User: {u}\nAssistant: {a}" for u, a in chat_history])
                prompt = (
                    "You are a helpful personal assistant. Use the conversation history to answer the user's question.\n"
                    f"Conversation history:\n{history_text}\n\nUser: {q}\nAssistant:"
                )
                if self.llm:
                    try:
                        resp = self.llm(prompt)
                        return {"answer": resp, "source_documents": []}
                    except Exception:
                        return MockChain()(inputs)
                else:
                    return MockChain()(inputs)

        return OpenAIOnlyChain(os.getenv("OPENAI_API_KEY"))
    except Exception:
        return MockChain()
