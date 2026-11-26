-- Mounted only by the dedicated Phase2 synthetic test cluster.
DO $$
BEGIN
    IF current_database() <> 'fcp_phase2_test' THEN
        RAISE EXCEPTION 'Refusing non-Phase2 test database';
    END IF;
END $$;
COMMENT ON DATABASE fcp_phase2_test IS 'fcp-phase2-isolated-v1';
REVOKE CONNECT ON DATABASE fcp_phase2_test FROM PUBLIC;
GRANT CONNECT ON DATABASE fcp_phase2_test TO fcp_app, fcp_migrator;
