EXPLAIN ANALYZE SELECT id,year FROM books WHERE author_id=3 ORDER BY year DESC,id LIMIT 10;
EXPLAIN ANALYZE SELECT book_id FROM loans WHERE returned_on IS NULL AND due_on<current_date ORDER BY due_on;
