-- Infrastructure roles only: no Django tables or migrations are created.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'fcp_app') THEN
        CREATE ROLE fcp_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;
    EXECUTE format(
        'ALTER ROLE fcp_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD %L',
        btrim(pg_read_file('/run/secrets/database_password'), E' \t\r\n')
    );
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO fcp_app', current_database());
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'fcp_migrator') THEN
        CREATE ROLE fcp_migrator LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;
    EXECUTE format(
        'ALTER ROLE fcp_migrator LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD %L',
        btrim(pg_read_file('/run/secrets/migration_password'), E' \t\r\n')
    );
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO fcp_migrator', current_database());
END $$;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO fcp_app;
GRANT USAGE, CREATE ON SCHEMA public TO fcp_migrator;
ALTER DEFAULT PRIVILEGES FOR ROLE fcp_migrator IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO fcp_app;
ALTER DEFAULT PRIVILEGES FOR ROLE fcp_migrator IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO fcp_app;
