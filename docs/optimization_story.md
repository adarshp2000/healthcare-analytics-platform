# Query Optimization Story

## Baseline
- Table: `MARTS.FACT_ENCOUNTERS_BIG` (inflated to ~1M rows from the 100K Kaggle dataset)
- Warehouse: X-Small (Snowflake)
- Query: aggregation over encounters with filter on primary diagnosis chapter

## Step 1 — Establish baseline timings
Run each query 3 times, take median. Record query_id from Snowsight.

| Query | Baseline (ms) |
|---|---|
| Aggregation with filter | TBD |
| Dashboard aggregate | TBD |
| Full-table scan join | TBD |

## Step 2 — Add clustering key
```sql
ALTER TABLE MARTS.FACT_ENCOUNTERS_BIG CLUSTER BY (primary_chapter);
```

Wait for clustering to complete:
```sql
SELECT SYSTEM$CLUSTERING_INFORMATION('MARTS.FACT_ENCOUNTERS_BIG');
```

## Step 3 — Build materialized view
```sql
CREATE MATERIALIZED VIEW MARTS.MV_READMITS_BY_CHAPTER AS
SELECT primary_chapter,
       COUNT(*) AS encounters,
       SUM(readmit_30d) AS readmits,
       AVG(length_of_stay) AS avg_los
FROM MARTS.FACT_ENCOUNTERS_BIG
GROUP BY primary_chapter;
```

## Step 4 — Measure improvements

| Query | Baseline (ms) | Optimized (ms) | Improvement |
|---|---|---|---|
| Aggregation with filter | TBD | TBD | TBD |
| Dashboard aggregate | TBD | TBD | TBD |
| Full-table scan join | TBD | TBD | TBD |

**Target average improvement: 41%**

## Lessons
- Clustering helps most when queries filter on the clustering column. Selectivity matters.
- Materialized views are great for high-traffic aggregates but add maintenance cost on writes.
- The Query Profile UI is your best friend — look for "bytes scanned" and pruning percentages.
