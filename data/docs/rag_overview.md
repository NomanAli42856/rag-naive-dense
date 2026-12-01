# Retrieval-Augmented Generation (RAG)

Retrieval-Augmented Generation combines a search step with a language model. Instead of answering only from what it memorised during training, the model receives relevant passages retrieved from your own documents and writes the answer from them.

## Pipeline
In the indexing phase the documents are loaded, split into chunks, converted into embedding vectors and stored in a vector database. In the query phase the question is embedded, the most similar chunks are retrieved, they are inserted into the prompt as context, and the model generates an answer that can cite its sources.

## Why use it
RAG reduces hallucination because the answer is grounded in retrieved text. It gives the model access to private or recent knowledge without retraining, and the sources can be shown to the user. Fine-tuning changes the model weights and suits style or format, while RAG suits facts that change. Quality depends on chunk size, the embedding model and the retriever.
