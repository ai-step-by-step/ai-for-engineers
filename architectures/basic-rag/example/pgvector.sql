-- Exact and approximate search with permissions, over 60,000 random vectors. It takes some minutes.
-- With Docker, in this folder. The container has no network and is deleted at the end:
-- docker run -d --rm --name pgvector-test --shm-size 1g --network none -e POSTGRES_HOST_AUTH_METHOD=trust pgvector/pgvector:pg17
-- docker exec -i pgvector-test psql -U postgres -q -t < pgvector.sql
-- docker stop pgvector-test
CREATE EXTENSION vector;
CREATE TABLE chunks (id int PRIMARY KEY, access text[], embedding vector(768));
-- Half of the chunks are for everyone, and 1% only for HR.
INSERT INTO chunks
SELECT i, CASE WHEN i % 100 = 0 THEN '{hr}'::text[] WHEN i % 2 = 0 THEN '{sales,support}' ELSE '{public}' END,
       (SELECT array_agg(random() - 0.5) FROM generate_series(1, 768) WHERE i = i)::vector(768)
FROM generate_series(1, 60000) i;
CREATE TABLE questions AS
SELECT (SELECT array_agg(random() - 0.5) FROM generate_series(1, 768) WHERE i = i)::vector(768) AS vector FROM generate_series(1, 20) i;
ANALYZE;

CREATE FUNCTION test(name text, groups text[]) RETURNS text LANGUAGE plpgsql AS $$
DECLARE q record; start timestamptz; n int; times float[] := '{}'; found int[] := '{}';
BEGIN
  FOR round IN 1..2 LOOP  -- the first round only fills the memory
    times := '{}'; found := '{}';
    FOR q IN SELECT * FROM questions LOOP
      start := clock_timestamp();
      EXECUTE 'SELECT count(*) FROM (SELECT id FROM chunks WHERE access && $1 ORDER BY embedding <=> $2 LIMIT 5) s' INTO n USING groups, q.vector;
      times := times || extract(epoch FROM clock_timestamp() - start) * 1000;
      found := found || n;
    END LOOP;
  END LOOP;
  RETURN (SELECT format('%s: %s ms, %s of 5 chunks', name, round(percentile_cont(0.5) WITHIN GROUP (ORDER BY t)::numeric, 1), (SELECT round(avg(f), 1) FROM unnest(found) f)) FROM unnest(times) t);
END $$;

SELECT test('exact, reads everything', '{public,sales,support,hr}');
SELECT test('exact, reads only HR', '{hr}');
CREATE INDEX groups ON chunks USING gin (access);
SELECT test('exact, reads only HR, with an index on the groups', '{hr}');
DROP INDEX groups;
SET maintenance_work_mem = '600MB';
CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);
SET enable_seqscan = off;  -- to force the approximate index
SELECT test('HNSW, reads everything', '{public,sales,support,hr}');
SELECT test('HNSW, reads only HR', '{hr}');
SET hnsw.iterative_scan = off;  -- the default before pgvector 1.0
SELECT test('HNSW without iterative scans, reads everything', '{public,sales,support,hr}');
SELECT test('HNSW without iterative scans, reads only HR', '{hr}');
