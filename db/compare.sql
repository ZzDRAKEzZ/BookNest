SELECT table_name,column_name, data_type, is_nullable, column_default, is_identity
FROM information_schema.columns WHERE table_schema='public' AND table_name <> 'alembic_version' ORDER BY table_name, ordinal_position;
SELECT conrelid::regclass,conname,pg_get_constraintdef(oid) FROM pg_constraint WHERE connamespace='public'::regnamespace AND conrelid::regclass::text<>'alembic_version' ORDER BY conname;
SELECT indexdef FROM pg_indexes WHERE schemaname='public' AND tablename<>'alembic_version' ORDER BY indexname;
