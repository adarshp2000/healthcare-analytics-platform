-- Phase 6: Query optimization demo
-- 1. Inflate the dataset to make optimizations visible
-- 2. Add a clustering key
-- 3. Build a materialized view
-- 4. Measure improvement against a baseline

USE SCHEMA HEALTHCARE_ANALYTICS.MARTS;

-- Step 1: 10x the data to ~1M rows
CREATE OR REPLACE TABLE FACT_ENCOUNTERS_BIG AS
SELECT
    f.*,
    n.SEQ4() AS replica_id
FROM FACT_ENCOUNTERS f
CROSS JOIN TABLE(GENERATOR(ROWCOUNT => 10)) n;

-- Step 2: Baseline query (time it in Snowsight; note query_id from Query History)
SELECT
    primary_chapter,
    COUNT(*) AS encounters,
    AVG(length_of_stay) AS avg_los,
    AVG(readmit_30d::FLOAT) AS readmit_rate
FROM FACT_ENCOUNTERS_BIG
GROUP BY primary_chapter;

-- Step 3: Add clustering key
ALTER TABLE FACT_ENCOUNTERS_BIG CLUSTER BY (primary_chapter);

-- Wait for clustering, then check
SELECT SYSTEM$CLUSTERING_INFORMATION('FACT_ENCOUNTERS_BIG');

-- Step 4: Re-run baseline. Look at Query Profile -> bytes scanned should drop.
SELECT primary_chapter, COUNT(*)
FROM FACT_ENCOUNTERS_BIG
WHERE primary_chapter = 'Circulatory'
GROUP BY primary_chapter;

-- Step 5: Materialized view for repeat dashboard aggregates
CREATE OR REPLACE MATERIALIZED VIEW MV_READMITS_BY_CHAPTER AS
SELECT
    primary_chapter,
    COUNT(*)        AS encounters,
    SUM(readmit_30d) AS readmits,
    AVG(length_of_stay) AS avg_los
FROM FACT_ENCOUNTERS_BIG
GROUP BY primary_chapter;

-- Step 6: Query the MV (should be near-instant)
SELECT * FROM MV_READMITS_BY_CHAPTER;

-- Document baseline vs optimized timings in docs/optimization_story.md
