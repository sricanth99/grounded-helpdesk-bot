"""Try chat models in order; keep the first that answers in JSON mode. Run: python -m rag.pick_chat_model
A model can appear in the model list and still refuse chat requests (for example when it is retired),
so this sends one tiny real request to each candidate instead of trusting the list.
"""
import json

from rag.core import client, save_setting

CANDIDATES = [  # stable flash models first, previews last
    "gemini-3.5-flash", "gemini-3.6-flash", "gemini-3.7-flash", "gemini-3.8-flash",
    "gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-2.5-flash",
]

if __name__ == "__main__":
    for model in CANDIDATES:
        print(f"trying {model} ...", flush=True)
        try:
            r = client().with_options(max_retries=0, timeout=30).chat.completions.create(
                model=model, temperature=0, response_format={"type": "json_object"},
                messages=[{"role": "user", "content": 'Reply with JSON only: {"ok": true}'}],
            )
            if json.loads(r.choices[0].message.content or "{}").get("ok") is True:
                save_setting(chat_model=model)
                print(f"{model}: OK (saved as the chat model)")
                break
            print(f"{model}: answered, but not valid JSON")
        except Exception as e:  # noqa: BLE001 - report and try the next one
            print(f"{model}: {type(e).__name__} {getattr(e, 'status_code', '')}")
    else:
        raise SystemExit("No candidate worked. Paste this output to Claude.")
