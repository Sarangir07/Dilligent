import importlib, traceback, sys

modules = ["langchain", "openai", "pinecone"]
for m in modules:
    try:
        importlib.import_module(m)
        print(m + " OK")
    except Exception:
        print(m + " IMPORT ERROR")
        traceback.print_exc()

print("Python:", sys.version)
