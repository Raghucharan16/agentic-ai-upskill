# %% [markdown]
# # Ch09 — Small-to-big retrieval and contextual chunk headers

# %%
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import re

import numpy as np

from common.chunking import fixed_chunks
from common.data import load_corpus
from common.llm import embed


# %% Parents = markdown sections; children = small pieces of each section
def sections(doc):
    title = doc["text"].splitlines()[0].lstrip("# ").strip()
    for i, part in enumerate(re.split(r"\n(?=## )", doc["text"])[1:]):
        heading = part.splitlines()[0].lstrip("# ").strip()
        yield {"id": f"{doc['source']}#s{i}", "title": title, "heading": heading, "text": part.strip()}


parents = [s for d in load_corpus() for s in sections(d)]
children = []
for p in parents:
    for j, piece in enumerate(fixed_chunks(p["text"], size=120, overlap=30)):
        children.append({"id": f"{p['id']}.c{j}", "parent": p["id"], "text": piece, "title": p["title"], "heading": p["heading"]})
by_id = {p["id"]: p for p in parents}
print(f"{len(parents)} parents, {len(children)} children")


# %% Contextual header: embed "Title > Heading: text" instead of raw text
def index(with_headers):
    texts = [f"{c['title']} > {c['heading']}: {c['text']}" if with_headers else c["text"] for c in children]
    return embed(texts)


def small_to_big(query, vecs, k=2):
    order = np.argsort(-(vecs @ embed([query])[0]))
    seen = []
    for i in order:  # walk children, return unique parents
        pid = children[i]["parent"]
        if pid not in seen:
            seen.append(pid)
        if len(seen) == k:
            break
    return [by_id[p] for p in seen]


plain, headed = index(False), index(True)

# %%
for q in ["how long are vouchers valid", "do I need ID", "seat selection perk"]:
    print(f"\nQ: {q}")
    print("  plain  :", [p["id"] for p in small_to_big(q, plain)])
    print("  headers:", [p["id"] for p in small_to_big(q, headed)])
print("\nparent returned to the LLM:\n", small_to_big("how long are vouchers valid", headed)[0]["text"])
