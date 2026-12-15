"""Confirm the configured models exist for this key. Run: python -m rag.check_models"""
from rag.core import client, CHAT_MODEL, EMBED_MODEL, PROVIDER

if __name__ == "__main__":
    ids = sorted(m.id.removeprefix("models/") for m in client().models.list())
    print(f"Provider: {PROVIDER}")
    for name in (CHAT_MODEL, EMBED_MODEL):
        print(f"  {name}: {'OK' if name in ids else 'NOT AVAILABLE'}")
    print("  Chat models:", ", ".join(i for i in ids if ("flash" in i or "gpt-" in i) and "embed" not in i)[:600])
    print("  Embedding models:", ", ".join(i for i in ids if "embed" in i))
    if CHAT_MODEL not in ids or EMBED_MODEL not in ids:
        raise SystemExit("A configured model is missing: set CHAT_MODEL / EMBED_MODEL to one listed above.")
