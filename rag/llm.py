"""Answer generation.

Providers (choose with --provider or the LLM_PROVIDER environment variable):

* ``extractive`` (default) - NO language model. Returns the most relevant sentences from the retrieved
  chunks with citations. Works offline and is useful to test retrieval on its own.
* ``ollama``  - a local model served by Ollama (https://ollama.com). Default URL http://localhost:11434.
* ``openai``  - any OpenAI-compatible chat endpoint (OpenAI, Groq, Together, LM Studio, vLLM, ...).
  Set OPENAI_API_KEY and optionally OPENAI_BASE_URL.
"""
import os
import re

import requests

STOPWORDS = set("""a an and are as at be by can do does for from how i in is it its of on or that the this to was what when where which who why will with you your
use used using should would could about into than then them they their there these those been being have has had not no yes""".split())

SYSTEM_PROMPT = ("You are a careful teaching assistant. Answer the question using ONLY the numbered context passages. "
                 "Cite the passages you used like [1] or [2]. If the context does not contain the answer, say "
                 "'I could not find this in the documents.' Keep the answer short and clear.")


def tokens(text: str):
    """Lower-case keywords with a crude plural strip so 'producers' matches 'producer'."""
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOPWORDS or len(w) <= 1:
            continue
        out.append(w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w)
    return out


def build_prompt(question: str, contexts):
    """contexts = list of {source, text}. Returns the user message sent to the language model."""
    blocks = [f"[{i}] (source: {c['source']})\n{c['text']}" for i, c in enumerate(contexts, 1)]
    return "Context:\n" + "\n\n".join(blocks) + f"\n\nQuestion: {question}\nAnswer:"


def extractive_answer(question: str, contexts, max_sentences: int = 3):
    q = set(tokens(question))
    scored = []
    for rank, c in enumerate(contexts, 1):
        for sent in re.split(r"(?<=[.!?])\s+", c["text"]):
            overlap = len(q & set(tokens(sent)))
            if overlap and len(sent.split()) >= 5:  # skip headings and fragments
                scored.append((overlap - 0.05 * rank, rank, sent.strip()))
    if not scored:
        return "I could not find this in the documents."
    best = []
    for item in sorted(scored, key=lambda t: -t[0]):  # skip sentences already covered (chunks overlap)
        norm = " ".join(item[2].lower().split())
        if any(norm in b or b in norm for b in (" ".join(x[2].lower().split()) for x in best)):
            continue
        best.append(item)
        if len(best) == max_sentences:
            break
    return "(extractive mode, no LLM) " + " ".join(f"{s} [{r}]" for _, r, s in best)


def _post(url, payload, headers=None, timeout=120):
    try:
        resp = requests.post(url, json=payload, headers=headers or {}, timeout=timeout)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        raise RuntimeError(f"LLM request to {url} failed: {exc}") from exc


def ollama_answer(question, contexts, model=None):
    base = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
    payload = {"model": model or os.getenv("LLM_MODEL", "llama3.2"), "stream": False,
               "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": build_prompt(question, contexts)}]}
    return _post(f"{base}/api/chat", payload)["message"]["content"].strip()


def openai_answer(question, contexts, model=None):
    key = os.getenv("OPENAI_API_KEY", "")
    base = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    if not key and "api.openai.com" in base:
        raise RuntimeError("OPENAI_API_KEY is not set.")
    payload = {"model": model or os.getenv("LLM_MODEL", "gpt-4o-mini"), "temperature": 0.1,
               "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": build_prompt(question, contexts)}]}
    data = _post(f"{base}/chat/completions", payload, {"Authorization": f"Bearer {key}"})
    return data["choices"][0]["message"]["content"].strip()


def generate(question, contexts, provider=None, model=None):
    provider = (provider or os.getenv("LLM_PROVIDER", "extractive")).lower()
    if provider == "extractive":
        return extractive_answer(question, contexts)
    if provider == "ollama":
        return ollama_answer(question, contexts, model)
    if provider == "openai":
        return openai_answer(question, contexts, model)
    raise ValueError(f"Unknown provider '{provider}'. Use extractive, ollama or openai.")
