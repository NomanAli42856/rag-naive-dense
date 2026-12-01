# Apache Airflow Workflow Orchestration

Airflow is a platform for authoring, scheduling and monitoring workflows. A workflow is written in Python as a DAG, a directed acyclic graph of tasks in which every task is a node and the arrows define dependencies. Acyclic means the graph has no loops.

## Scheduling
Each DAG has a schedule, for example daily at 02:00, and Airflow starts a DAG run at every interval. A task is created from an operator, such as a Python operator or a Bash operator. The scheduler decides when tasks are ready, and workers execute them.

## Reliability
Tasks can be retried automatically after a failure, and you can set alerts and timeouts. The web interface shows the status of every run and task, the logs and the history. Airflow orchestrates other tools: it triggers an Airbyte sync, then a dbt run, then a data quality check, but it does not process the data itself.
