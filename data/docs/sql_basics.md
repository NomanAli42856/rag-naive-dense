# SQL Fundamentals

SQL is the standard language for querying and managing relational databases. A query describes what result you want, and the database decides how to compute it.

## Filtering and grouping
WHERE filters individual rows before any grouping happens. GROUP BY collects rows into groups so that aggregate functions such as COUNT, SUM, AVG, MIN and MAX can summarise each group. HAVING filters the groups after aggregation, so a condition such as COUNT(*) > 5 belongs in HAVING and not in WHERE. The logical order is FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY and LIMIT.

## NULL values
NULL means unknown. It is tested with IS NULL, never with = NULL. Aggregate functions skip NULL values, except COUNT(*), which counts every row. COALESCE replaces NULL with a default value.

## Window functions
A window function calculates across related rows without collapsing them. ROW_NUMBER numbers rows, RANK gives tied rows the same rank and then skips numbers, and DENSE_RANK gives ties the same rank without gaps. PARTITION BY restarts the calculation for each group, which is how you get the top three products in every category.
