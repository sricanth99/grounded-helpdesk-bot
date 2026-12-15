"""Measure the retrieval gate on a TUNING set (never the test set) and save it.
Run: python -m rag.calibrate

The gate only refuses questions that clearly match nothing. It sits just below the
weakest in-scope tuning question, so in-scope questions are never blocked by it;
near-misses are left to the model rules and the citation check.
"""
import json

import numpy as np

from rag.core import EMBED_MODEL, INDEX_PATH, embed, save_setting

IN_SCOPE = [
    "what's the return window for plus members",
    "do opened projectors have a fee when returned",
    "how fast is next day delivery and what does it cost",
    "can i split payment between a gift card and my visa",
    "student discount on headphones",
    "my smart plug won't connect to 5ghz wifi",
    "how long does a kestrel protect repair take",
    "how do i reset my password",
    "do you take apple pay",
    "trade in my old game console",
]
OFF_TOPIC = [
    "what's the weather in paris tomorrow",
    "recommend a good pizza recipe",
    "who won the football world cup",
    "translate hello into japanese",
    "how do i file my income taxes",
]

if __name__ == "__main__":
    idx = json.loads(INDEX_PATH.read_text())
    vecs = np.array(idx["vectors"], dtype=np.float32)
    q = embed(IN_SCOPE + OFF_TOPIC)
    top = (q @ vecs.T).max(axis=1)
    ins, off = top[: len(IN_SCOPE)], top[len(IN_SCOPE):]
    gate = round(float(ins.min()) - 0.05, 3)
    print(f"{EMBED_MODEL}: in-scope top similarity {ins.min():.3f}-{ins.max():.3f}; off-topic {off.min():.3f}-{off.max():.3f}")
    print(f"Gate set to {gate} (weakest in-scope minus 0.05). Off-topic below gate: {(off < gate).sum()}/{len(off)}")
    save_setting(embed_model=EMBED_MODEL, min_similarity=gate)
