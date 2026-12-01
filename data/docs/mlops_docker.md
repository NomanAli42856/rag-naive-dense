# MLOps and Docker

MLOps is the set of practices for building, deploying and maintaining machine learning systems reliably. It covers versioning, automated testing, deployment, monitoring and retraining.

## Docker
Docker packages an application together with its libraries and settings into an image. A container is a running instance of an image, and it behaves the same on a laptop, a server or the cloud. This solves the problem that code works on one machine but not on another, so Docker is a key tool for reproducibility and for deploying models. The image is described in a Dockerfile.

## Monitoring
After deployment the model must be monitored. Data drift means the input data changes over time, and concept drift means the relationship between inputs and the target changes. When performance drops, the model is retrained. Experiment trackers such as MLflow record parameters, metrics and artefacts of every run.
