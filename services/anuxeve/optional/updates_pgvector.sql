-- Optional operator operation for an approved database. Run with each
-- statement in autocommit, not inside an explicit transaction.
-- Install pgvector 0.8 or newer on the PostgreSQL host beforehand.
CREATE EXTENSION IF NOT EXISTS vector;
-- The expression is deliberately over the existing public-index document
-- table. Its normal privacy deletions remove ANN rows in the same transaction.
CREATE INDEX CONCURRENTLY IF NOT EXISTS update_discovery_ann_v1
 ON update_discovery_docs USING hnsw ((vector::vector(384)) vector_cosine_ops)
 WHERE vector IS NOT NULL;
