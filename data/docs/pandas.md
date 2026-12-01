# Pandas for Data Analysis

Pandas is a Python library for working with tabular data. Its two main structures are the Series, a labelled column, and the DataFrame, a table of columns that share an index.

## Loading and inspecting
pd.read_csv loads a file into a DataFrame. Use head, info, describe and shape for a first look, and isna().sum() to count missing values in every column.

## Cleaning
fillna replaces missing values and dropna removes them. To drop duplicate rows use drop_duplicates, and pass subset=[...] to choose which columns define a duplicate. The str accessor provides text tools such as strip, lower and title, and pd.to_datetime converts text to dates.

## Summarising
groupby splits the data into groups and applies an aggregation, similar to SQL GROUP BY. merge joins two DataFrames on a key and pivot_table builds a summary table. Pandas keeps the whole dataset in memory, so for data larger than RAM consider Spark or DuckDB.
