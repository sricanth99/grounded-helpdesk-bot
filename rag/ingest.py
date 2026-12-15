"""Build rag/index.json from docs/. Run: python -m rag.ingest"""
from rag.core import build_index, EMBED_MODEL

if __name__ == "__main__":
    idx = build_index()
    print(f"Indexed {len(idx['chunks'])} chunks from docs/ with {EMBED_MODEL}.")
