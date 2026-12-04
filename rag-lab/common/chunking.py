"""Reference chunkers (graduated from ch02). Sizes are in characters."""


def fixed_chunks(text, size=400, overlap=0):
    step = max(1, size - overlap)
    return [text[i : i + size] for i in range(0, len(text), step) if text[i : i + size].strip()]


def recursive_chunks(text, size=400, separators=("\n## ", "\n\n", "\n", ". ", " ")):
    """Split on the coarsest separator that keeps pieces under `size`, then merge small pieces."""
    if len(text) <= size:
        return [text] if text.strip() else []
    sep = next((s for s in separators if s in text), None)
    if sep is None:
        return fixed_chunks(text, size)
    parts = [p if i == 0 else sep.lstrip("\n") + p for i, p in enumerate(text.split(sep))]
    rest = separators[separators.index(sep) + 1 :]
    chunks, buf = [], ""
    for part in parts:
        if len(part) > size:
            if buf.strip():
                chunks.append(buf)
            buf = ""
            chunks.extend(recursive_chunks(part, size, rest or (" ",)))
        elif len(buf) + len(part) + 1 <= size:
            buf = f"{buf}\n{part}" if buf else part
        else:
            if buf.strip():
                chunks.append(buf)
            buf = part
    if buf.strip():
        chunks.append(buf)
    return chunks


def chunk_corpus(docs, size=400, chunker=recursive_chunks):
    out = []
    for d in docs:
        for i, c in enumerate(chunker(d["text"], size)):
            out.append({"id": f"{d['source']}#{i}", "source": d["source"], "text": c.strip()})
    return out
