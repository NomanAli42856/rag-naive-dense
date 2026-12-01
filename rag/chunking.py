"""Fixed-size character chunking with overlap (the 'naive' strategy)."""
import re


def strip_markdown(text: str) -> str:
    """Turn markdown headings into plain sentences so they do not leak '#' symbols into chunks."""
    out = []
    for line in text.splitlines():
        m = re.match(r"^#{1,6}\s+(.*)$", line)
        if m:
            head = m.group(1).strip()
            line = head if head.endswith((".", "!", "?")) else head + "."
        out.append(line)
    return "\n".join(out)


def chunk_text(text: str, size: int = 500, overlap: int = 100):
    """Split text into overlapping pieces, snapping cut points to word boundaries.

    Returns a list of strings. `overlap` characters are repeated between neighbouring
    chunks so that a sentence cut in half still appears whole in one of them.
    """
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be >= 0 and smaller than size")
    text = " ".join(text.split())  # collapse whitespace and newlines
    chunks, start, n = [], 0, len(text)
    while start < n:
        end = min(start + size, n)
        if end < n:
            cut = text.rfind(" ", start + size // 2, end)
            if cut != -1:
                end = cut
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= n:
            break
        nxt = end - overlap
        if nxt > start:
            sp = text.find(" ", nxt, end)  # start the next chunk at a word boundary
            nxt = sp + 1 if sp != -1 else nxt
        start = nxt if nxt > start else end
    return chunks


def chunk_documents(docs, size: int = 500, overlap: int = 100):
    """Chunk every document and attach metadata used later for citations."""
    out = []
    for doc in docs:
        for i, piece in enumerate(chunk_text(strip_markdown(doc["text"]), size, overlap)):
            out.append({"chunk_id": f"{doc['doc_id']}#{i}", "doc_id": doc["doc_id"], "title": doc["title"], "text": piece})
    return out
