"""Web app: chat page + /api/ask. Run: uvicorn app.main:app --port 8000"""
from __future__ import annotations

import os

os.environ.setdefault("AI_RETRIES", "2")  # live visitors: fail fast, not 48 s
os.environ.setdefault("AI_TIMEOUT", "15")
import time
from collections import defaultdict
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from rag.core import DOCS_DIR, MAX_QUESTION_CHARS, MIN_SIMILARITY, Retriever, answer_question

ARTICLES = len(list(DOCS_DIR.glob("*.md")))

DAILY_LIMIT = int(os.environ.get("DAILY_LIMIT", "200"))     # all visitors together
PER_VISITOR_LIMIT = int(os.environ.get("PER_VISITOR_LIMIT", "20"))

STATIC = Path(__file__).parent / "static"
app = FastAPI(title="Grounded help-desk bot")
app.mount("/static", StaticFiles(directory=STATIC), name="static")
retriever = Retriever()

_day = ""
_total = 0
_per_ip: dict[str, int] = defaultdict(int)


def _count(ip: str) -> None:
    """Cost guard for a public demo: cap questions per day, overall and per visitor."""
    global _day, _total
    today = time.strftime("%Y-%m-%d")
    if today != _day:
        _day, _total = today, 0
        _per_ip.clear()
    if _total >= DAILY_LIMIT:
        raise HTTPException(429, "The demo has reached today's question limit. Please try again tomorrow.")
    if _per_ip[ip] >= PER_VISITOR_LIMIT:
        raise HTTPException(429, f"You've asked {PER_VISITOR_LIMIT} questions today. Please try again tomorrow.")
    _total += 1
    _per_ip[ip] += 1


class Ask(BaseModel):
    question: str


@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")


@app.post("/api/ask")
def ask(body: Ask, request: Request):
    q = body.question.strip()
    if not q:
        raise HTTPException(400, "Please type a question.")
    if len(q) > MAX_QUESTION_CHARS:
        raise HTTPException(400, f"Please keep questions under {MAX_QUESTION_CHARS} characters.")
    ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "?").split(",")[0]
    _count(ip)
    try:
        # gate + article count let the page show the real checks behind each answer
        return {**answer_question(q, retriever).to_dict(), "gate": MIN_SIMILARITY, "articles": ARTICLES}
    except Exception:  # AI provider busy or down: say so plainly instead of a stack trace
        raise HTTPException(503, "The AI service is busy right now. Please try again in a minute.")


@app.post("/api/handoff")
def handoff():
    # Demo only: nothing is stored or sent. In a real deployment this would create a support ticket.
    return {"ok": True}


@app.get("/api/doc/{doc_id}")
def doc(doc_id: str):
    """Lets visitors open a cited article and check the answer against it."""
    path = (Path(__file__).resolve().parent.parent / "docs" / f"{doc_id}.md")
    if not doc_id.replace("-", "").isalnum() or not path.exists():
        raise HTTPException(404, "Article not found.")
    return {"id": doc_id, "markdown": path.read_text()}


@app.get("/api/health")
def health():
    return {"ok": True, "questions_today": _total, "daily_limit": DAILY_LIMIT}
