# The Transformer and Self-Attention

The Transformer, introduced in the 2017 paper Attention Is All You Need, is a neural network architecture that relies on attention instead of recurrence or convolution. It is the basis of BERT, GPT and most modern language models.

## Self-attention
Each token is projected into a query, a key and a value. The query of one token is compared with the keys of all tokens to produce weights, and the output is the weighted sum of the values. The formula is softmax(QK^T / sqrt(d_k)) V. Dividing by the square root of d_k stops the softmax from saturating. Multi-head attention runs several attentions in parallel so that different heads learn different relationships.

## Positional encoding
Attention has no built-in sense of word order, because it treats the input as a set. A positional encoding, made of sine and cosine functions in the original paper, is added to the token embeddings so that the model knows the position of each token.

## Encoder and decoder
The encoder reads the whole input in parallel. The decoder generates one token at a time and uses masked self-attention, which blocks future tokens, plus cross-attention to the encoder output. Compared with RNNs, Transformers train in parallel and connect distant tokens in one step.
