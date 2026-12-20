BEGIN;
-- Synthetic workload in a rollback-only transaction.
INSERT INTO books(author_id,title,isbn,year)
SELECT 1+n%5,'Benchmark '||n,(9000000000000::bigint+n)::text,1900+n%120 FROM generate_series(1,30000) n;
INSERT INTO loans(book_id,user_id,issued_on,due_on,returned_on)
SELECT n+30,1,current_date-60,current_date-1,CASE WHEN n%500<>0 THEN current_date-5 END FROM generate_series(1,30000) n;
ANALYZE books;
ANALYZE loans;
\ir measure.sql
\ir indexes.sql
\ir measure.sql
ROLLBACK;
