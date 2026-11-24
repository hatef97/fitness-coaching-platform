-- Dedicated test cluster only; this script is never mounted in runtime PostgreSQL.
DO $$
BEGIN
    CREATE ROLE fcp_test_runner LOGIN NOSUPERUSER CREATEDB NOCREATEROLE;
    EXECUTE format('ALTER ROLE fcp_test_runner PASSWORD %L', btrim(pg_read_file('/run/secrets/test_database_password'), E' \t\r\n'));
    ALTER DATABASE fcp_test_control OWNER TO fcp_test_runner;
END $$;
COMMENT ON DATABASE fcp_test_control IS 'fcp-isolated-test-cluster-v1';
REVOKE CONNECT ON DATABASE fcp_test_control FROM PUBLIC;
GRANT CONNECT ON DATABASE fcp_test_control TO fcp_test_runner;
