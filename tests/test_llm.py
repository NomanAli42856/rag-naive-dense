"""The LLM back-ends are tested against a tiny local HTTP server, so no API key or model is needed."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from rag import llm

CONTEXTS = [{"source": "dbt.md", "text": "dbt transforms data inside the warehouse with SQL models."}]
SEEN = {}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        SEEN["path"], SEEN["body"], SEEN["auth"] = self.path, body, self.headers.get("Authorization")
        if self.path.endswith("/api/chat"):
            out = {"message": {"role": "assistant", "content": " ollama says hi [1] "}}
        else:
            out = {"choices": [{"message": {"role": "assistant", "content": " openai says hi [1] "}}]}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


@pytest.fixture()
def server():
    srv = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


def test_prompt_contains_numbered_context_and_question():
    p = llm.build_prompt("What is dbt?", CONTEXTS)
    assert "[1] (source: dbt.md)" in p and "Question: What is dbt?" in p


def test_extractive_answer_cites_and_abstains():
    ans = llm.generate("What does dbt transform?", CONTEXTS, "extractive")
    assert "[1]" in ans and "dbt transforms data" in ans
    assert llm.generate("zebra giraffe", CONTEXTS, "extractive").startswith("I could not find")


def test_ollama_provider(server, monkeypatch):
    monkeypatch.setenv("OLLAMA_URL", server)
    assert llm.generate("What is dbt?", CONTEXTS, "ollama", "tiny") == "ollama says hi [1]"
    assert SEEN["path"] == "/api/chat" and SEEN["body"]["model"] == "tiny" and SEEN["body"]["stream"] is False
    assert "What is dbt?" in SEEN["body"]["messages"][1]["content"]


def test_openai_compatible_provider(server, monkeypatch):
    monkeypatch.setenv("OPENAI_BASE_URL", server + "/v1")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    assert llm.generate("What is dbt?", CONTEXTS, "openai", "m") == "openai says hi [1]"
    assert SEEN["path"] == "/v1/chat/completions" and SEEN["auth"] == "Bearer sk-test"


def test_errors_are_clear(monkeypatch):
    monkeypatch.setenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        llm.generate("q", CONTEXTS, "openai")
    with pytest.raises(ValueError):
        llm.generate("q", CONTEXTS, "nope")
    monkeypatch.setenv("OLLAMA_URL", "http://127.0.0.1:9")
    with pytest.raises(RuntimeError, match="failed"):
        llm.generate("q", CONTEXTS, "ollama")
