# Data Ingestion with Airbyte and Kafka

Ingestion is the first step of a pipeline: bringing data from sources into your storage.

## Airbyte
Airbyte is an open-source ELT tool with hundreds of ready-made connectors. In Airbyte a source is where data comes from, such as PostgreSQL or an API, and a destination is where it is loaded, such as Snowflake or BigQuery. A connection links a source to a destination and defines the sync schedule and whether the sync is full or incremental.

## Kafka
Apache Kafka is a distributed event streaming platform for real-time data. A producer publishes messages to a topic, and a consumer subscribes to the topic and reads the messages. Topics are split into partitions so that many consumers can read in parallel, and brokers are the servers that store the messages. Kafka suits click streams, sensor data and any use case that needs data within seconds instead of in nightly batches.
