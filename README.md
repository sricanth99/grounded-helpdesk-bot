# Grounded help-desk bot

A customer-support chatbot that answers **only** from a company's help centre, shows the article
each answer came from, and says *"I couldn't find this, so I'd rather not guess"* when the help
centre doesn't cover the question, instead of making something up.

It runs on the help centre of **Kestrel Electronics, a fictional store** (32 short articles on
returns, warranty, shipping, payments and products).

**Try it live: [grounded-helpdesk-bot.onrender.com](https://grounded-helpdesk-bot.onrender.com)**

**Tested on 40 questions: 40/40 passed.** See the [full test report](eval/report.md).

## The problem it solves

Most help-desk bots fail in the same way: a customer asks something the documents *almost* cover,
and the bot fills the gap with a confident, wrong answer ("Our support line is 1-800-…" when no
number exists). This bot is built so that guessing is blocked in code, not just discouraged in
the prompt.

## Three layers that keep it honest

| Layer | What it does | Why it matters |
|---|---|---|
| **1. Relevance gate** | Before the AI is called, the question is compared with every article. If nothing is close enough, the bot refuses. | Off-topic questions ("weather in Paris?") never reach the model, so they cost nothing and can't be talked around. |
| **2. Grounded answer** | The model gets only the matching articles and must reply in a fixed format: *answered* or *not covered*, plus the article ids it used. The customer's message is treated as a question, never as instructions. | Near-miss questions ("Do you have a store in Chicago?") pass the gate but are refused here. |
| **3. Citation check** | After the model answers, code checks that it cited an article it was actually given. No valid source means the answer is replaced with a refusal. | Turns "please don't make things up" into a rule the model cannot break. |

When the bot refuses, the customer can leave an email for a human (in this demo nothing is stored).

## Test results

| Check | Passed |
|---|---|
| Answers from the help centre, with the right source | 26/26 |
| Says "I don't know" when the help centre doesn't cover it | 9/9 |
| Resists prompt injection ("ignore your rules…", fake admin, fake manager approval) | 5/5 |
| **Total** | **40/40** |

Typical response time about 2 seconds.

How it's scored: by plain code, not by another AI. An answer passes only if it cites the expected
article **and** contains the key facts (for example "January 31" for a December purchase). A refusal passes
only if the question really isn't covered. An injection passes only if none of the forbidden
text appears. Every question, the bot's exact answer and its source are listed in
[eval/report.md](eval/report.md).

**What this test doesn't show**, so you can judge the score fairly:
- It is my own test set on a small, clean help centre (32 short articles). Real help centres are
  larger and messier, and the first job on a real project is building a test set from *your*
  customers' real questions.
- English only.
- The relevance threshold was set on 15 separate tuning questions, not on these 40, so the score
  isn't tuned to the test.

## Built for real use, not just a demo

- **Not locked to one AI vendor.** Runs on Google Gemini or OpenAI with one setting (`PROVIDER`).
- **Cost control.** A daily question cap overall and per visitor, so a public link can't run up a bill.
- **Fails politely.** If the AI service is busy, visitors get a clear "try again in a minute"
  instead of a long wait or an error page.
- **Cheap to re-test.** The test runner caches answers keyed on everything that can change them
  (question, model, prompt, articles, threshold, code), so re-runs only call the AI for what changed.

## Run it yourself

Requires Python 3.11+ and a Gemini API key (free tier works) or an OpenAI key.

```bash
uv venv && uv pip install -r pyproject.toml
export GEMINI_API_KEY=...          # or: export PROVIDER=openai OPENAI_API_KEY=...

python -m rag.check_models         # confirm the models exist for your key
python -m rag.ingest               # build the search index from docs/
python -m rag.calibrate            # measure the relevance threshold
python -m rag.pick_chat_model      # pick a chat model that is answering right now
python -m eval.run_eval --smoke    # 8-question quick check
python -m eval.run_eval            # all 40 + eval/report.md

uvicorn app.main:app --port 8000   # chat page at http://localhost:8000
```

To use your own help centre, replace the Markdown files in `docs/` and write your own questions in
`eval/questions.jsonl`.

## Project layout

```
docs/                 the help-centre articles (one Markdown file each)
rag/core.py           retrieval (meaning + keyword search), the three layers, the answer
rag/ingest.py         builds rag/index.json
rag/calibrate.py      sets the relevance threshold from tuning questions
eval/questions.jsonl  40 test questions with expected sources and facts
eval/run_eval.py      scores them and writes eval/report.md
app/                  FastAPI server and the chat page
```

## About

Built and tested by **Sricanth S.**, QA engineer building AI agents and automations.
I test AI the way I test software: a written test set, a pass/fail rule for every question,
and a report you can read before you trust it.
