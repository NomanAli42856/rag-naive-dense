# Naive (Dense) RAG over a Course Knowledge Base

A small, readable implementation of **vanilla Retrieval-Augmented Generation**: split documents into fixed-size chunks, embed them,
retrieve the top-k most similar chunks for a question, and let a language model answer from those chunks.

This is **Approach 1 of 2** for the "RAG and Power BI" assignment. Approach 2 (advanced hybrid RAG) lives in a separate repository, `rag-hybrid-advanced`.

## Approach

```
INDEXING (once)                                           QUERY (every question)
 data/docs/*.md|txt|pdf                                    question
        |  loader.py                                             | embed with the same model
        v                                                        v
  documents --chunking.py--> fixed chunks (500 chars,      cosine similarity against all chunk vectors
                              100 overlap, word-aligned)         |  top-k (default 4)
        |  embedders.py                                          v
        v                                                  numbered context [1] [2] [3] [4]
  one vector per chunk --vectorstore.py--> index/                | llm.py builds the prompt
  (embeddings.npy + chunks.json + fingerprint)                   v
                                                           answer with citations + retrieved sources
```

| Stage | Choice | File |
|---|---|---|
| Load | `.txt`, `.md`, `.pdf` (pypdf) | `rag/loader.py` |
| Chunk | fixed 500 characters, 100 overlap, cut at word boundaries, markdown headings turned into sentences | `rag/chunking.py` |
| Embed | `sentence-transformers/all-MiniLM-L6-v2` (**default**) or offline `lsa` fallback (TF-IDF + SVD) | `rag/embedders.py` |
| Index | in-memory matrix of L2-normalised vectors, saved to `index/`, automatically rebuilt when documents or settings change | `rag/vectorstore.py` |
| Retrieve | cosine similarity, top-k | `rag/vectorstore.py`, `rag/pipeline.py` |
| Generate | extractive (offline), Ollama or OpenAI-compatible | `rag/llm.py` |

**Document collection:** `data/docs/` holds 14 short, original study notes (SQL, Git, dbt, Airflow, Kafka, Transformers, RAG...). Replace them with
your own `.md`, `.txt` or `.pdf` files to build a knowledge base of your own, then run `python main.py index` again.

## Setup

Requires Python 3.9 or newer.

```bash
git clone <this-repo-url>
cd rag-naive-dense
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`sentence-transformers` pulls in PyTorch (a large download) and fetches the embedding model (~90 MB) on first use. If you have no internet or want a
quick offline run, add `--embedder lsa` to every command below (or `export EMBEDDER=lsa`); it needs only scikit-learn.

## Run

```bash
python main.py index                                   # build the vector index
python main.py ask "What is the difference between ETL and ELT?"
python main.py chat                                    # interactive questions
python main.py ask "What is dbt?" --k 3 --json         # raw JSON output
python evaluate.py                                     # retrieval hit@k / MRR on data/eval_questions.json
python -m pytest -q                                    # unit tests
```

Useful options: `--docs DIR`, `--index DIR`, `--k N`, `--chunk-size N`, `--overlap N`, `--embedder sbert|lsa`, `--provider extractive|ollama|openai`.

## Choosing the answer generator

| `--provider` | What it does | Needs |
|---|---|---|
| `extractive` (default) | **No LLM.** Returns the best matching sentences from the retrieved chunks, with `[n]` citations. Good for checking retrieval offline. | nothing |
| `ollama` | A local open-weight model through [Ollama](https://ollama.com). | `ollama pull llama3.2`, Ollama running on `localhost:11434` |
| `openai` | Any OpenAI-compatible chat API (OpenAI, Groq, Together, LM Studio, vLLM...). | `OPENAI_API_KEY` (and optionally `OPENAI_BASE_URL`) |

```bash
# local model (free)
ollama pull llama3.2
python main.py ask "What is dbt?" --provider ollama --model llama3.2

# hosted API
export OPENAI_API_KEY=sk-...                  # Windows PowerShell: $env:OPENAI_API_KEY="sk-..."
python main.py ask "What is dbt?" --provider openai --model gpt-4o-mini
```

The prompt tells the model to use **only** the numbered context and to say it could not find the answer otherwise.

## Example output

Offline run (`--embedder lsa`, `--provider extractive`), copied from a real run:

```text
Question: What is the difference between ETL and ELT?

Answer: (extractive mode, no LLM) ETL stands for Extract, Transform, Load. [1] ELT stands for Extract, Load, Transform. [1] Use ETL when data must be masked or reduced before it is stored. [2] 

Retrieved context:
  [1] etl_elt.md                     score=0.867  ETL and ELT Pipelines. A data pipeline moves data from source systems to a place where it can be analysed. ETL...
  [2] etl_elt.md                     score=0.534  and dbt for transforming. Choosing. Use ETL when data must be masked or reduced before it is stored. Use ELT w...
  [3] etl_elt.md                     score=0.469  this pattern. ELT. ELT stands for Extract, Load, Transform. Raw data is loaded into the warehouse or lake firs...
```

## Evaluation

`evaluate.py` checks whether the correct **document** appears in the top-k results for 24 questions (16 direct, 8 paraphrased).

```text
MISS: How can I automatically check that a column has no duplicates or nulls? -> ['airflow.md', 'data_cleaning.md', 'pandas.md', 'mlops_docker.md']
embedder=lsa k=4 questions=24  hit@4=0.96  MRR=0.94
```

Honest reading: this is a **smoke test on a small, clean collection**, not a benchmark. The offline `lsa` embedder was used because the model download was not
possible in the environment where this was written; with `sbert` the numbers will differ. The single miss is a paraphrased question that shares almost no words with
the dbt document, which is exactly the kind of case where better embeddings or hybrid retrieval help (see `rag-hybrid-advanced`).

## What was tested

* `python -m pytest -q` (18 tests): chunking, index save/load and stale-index rebuild, retrieval of the correct document, extractive answers, and the Ollama and
  OpenAI-compatible clients against a **local mock HTTP server** (no API key needed).
* Not run where this code was written: the real `sentence-transformers` model (no internet) and real Ollama/OpenAI endpoints. Those code paths use the libraries'
  standard calls; run the commands above once on your machine and check that the answers look sensible.

## Limitations of naive RAG (why Approach 2 exists)

* Fixed-size chunks can split a sentence or separate a heading from its text.
* Pure dense search can miss exact terms such as error codes, names and abbreviations.
* There is no query rewriting, no re-ranking and no check for questions that are outside the documents; the model always gets four chunks, relevant or not.

## Project structure

```
rag-naive-dense/
  main.py              command line (index / ask / chat)
  evaluate.py          retrieval metrics
  rag/                 loader, chunking, embedders, vectorstore, llm, pipeline
  data/docs/           the document collection
  data/eval_questions.json
  tests/
  requirements.txt
```
