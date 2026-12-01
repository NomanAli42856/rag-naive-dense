"""Load .txt / .md / .pdf files from a folder into plain-text documents."""
import hashlib
from pathlib import Path

SUPPORTED = {".txt", ".md", ".pdf"}


def _read_pdf(path: Path) -> str:
    from pypdf import PdfReader  # imported lazily so .md/.txt users do not need it

    reader = PdfReader(str(path))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def load_documents(folder):
    """Return a list of {doc_id, title, text} dictionaries."""
    folder = Path(folder)
    if not folder.exists():
        raise FileNotFoundError(f"Document folder not found: {folder}")
    docs = []
    for path in sorted(folder.rglob("*")):
        if path.suffix.lower() not in SUPPORTED or not path.is_file():
            continue
        text = _read_pdf(path) if path.suffix.lower() == ".pdf" else path.read_text(encoding="utf-8", errors="ignore")
        text = text.strip()
        if not text:
            continue
        title = path.stem.replace("_", " ").title()
        for line in text.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break
        docs.append({"doc_id": str(path.relative_to(folder)), "title": title, "text": text})
    if not docs:
        raise ValueError(f"No .txt, .md or .pdf documents found in {folder}")
    return docs


def fingerprint(docs, *params) -> str:
    """Hash of the document contents and chunking settings; a changed hash means the saved index is stale."""
    h = hashlib.sha256()
    for d in docs:
        h.update(d["doc_id"].encode())
        h.update(hashlib.sha256(d["text"].encode()).digest())
    h.update(repr(params).encode())
    return h.hexdigest()
