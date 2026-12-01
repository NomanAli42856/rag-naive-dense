# Evaluating Machine Learning Models

A model must be tested on data it has not seen during training. The data is split into training, validation and test sets, and cross-validation rotates the folds to give a more stable estimate.

## Classification metrics
Accuracy is the share of correct predictions, but it is misleading when the classes are imbalanced: if only 1 percent of transactions are fraud, a model that always predicts not fraud reaches 99 percent accuracy and finds no fraud. Precision is TP divided by TP plus FP and measures how many predicted positives are correct. Recall is TP divided by TP plus FN and measures how many real positives were found. The F1 score is the harmonic mean of precision and recall.

## Overfitting
Overfitting means high training performance but poor performance on new data. It is reduced with more data, simpler models, regularisation, early stopping and cross-validation. Data leakage, where information from the test set or the future reaches the training process, gives unrealistically good scores.
