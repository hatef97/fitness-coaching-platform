-- Non-destructive rehearsal database inside the dedicated test cluster only.
SELECT 'CREATE DATABASE test_fcp_migrations' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'test_fcp_migrations') \gexec
\connect test_fcp_migrations
COMMENT ON DATABASE test_fcp_migrations IS 'fcp-isolated-migration-rehearsal-v1';
\i /run/setup/application-role.sql
