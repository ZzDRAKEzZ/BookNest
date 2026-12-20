CREATE INDEX ix_catalog ON books (author_id, year DESC, id);
CREATE INDEX ix_overdue ON loans (due_on) WHERE returned_on IS NULL;
