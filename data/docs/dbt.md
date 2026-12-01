# dbt (data build tool)

dbt transforms data that is already inside the warehouse. It is the T in ELT. You write each transformation as a SQL SELECT statement called a model, and dbt turns the models into tables or views and runs them in the right order based on their dependencies.

## Testing and documentation
dbt can test the data with checks such as unique, not_null, accepted_values and relationships between tables. It also generates documentation and a lineage graph that shows which models depend on which sources.

## Workflow
Models are plain text files, so they live in Git, are reviewed with pull requests and can be deployed with CI/CD. dbt does not extract or load data and it does not schedule itself; it is usually combined with Airbyte for loading and Airflow for scheduling.
