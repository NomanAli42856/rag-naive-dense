# ETL and ELT Pipelines

A data pipeline moves data from source systems to a place where it can be analysed.

## ETL
ETL stands for Extract, Transform, Load. Data is extracted from the sources, cleaned and reshaped on a separate processing server, and only the finished result is loaded into the warehouse. It was the standard approach when warehouses had limited compute, and tools such as Talend follow this pattern.

## ELT
ELT stands for Extract, Load, Transform. Raw data is loaded into the warehouse or lake first, and the transformation happens inside the warehouse using its own computing power. Modern cloud warehouses such as Snowflake scale easily, so ELT is now common. It keeps the raw data, which makes it possible to re-run transformations later, and it is typically built with Airbyte for loading and dbt for transforming.

## Choosing
Use ETL when data must be masked or reduced before it is stored. Use ELT when you want flexibility, fast loading and a full history of raw data.
