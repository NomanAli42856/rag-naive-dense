# Data Warehouses and Snowflake

A data warehouse stores cleaned, structured historical data for analytics, unlike an operational database that handles day-to-day transactions. Warehouse queries read large amounts of data, which is called OLAP, while transactional systems perform many small reads and writes, called OLTP.

## Snowflake
Snowflake is a cloud data warehouse. Its key idea is the separation of storage and compute. Data is stored once in cheap cloud storage, and independent compute clusters called virtual warehouses run the queries. Each team can start, resize or pause its own virtual warehouse without affecting the others, and you pay for the compute you actually use.

## Other features
Snowflake supports standard SQL, semi-structured data such as JSON, data sharing between accounts and time travel, which lets you query or restore data as it was in the past. Alternatives include Google BigQuery, Amazon Redshift and the open-source Greenplum line, which is a massively parallel warehouse based on PostgreSQL.
