-- 030: make session keys unique per tenant (PostgreSQL).
--
-- The runner swaps the old global UNIQUE(session_key) constraint for
-- UNIQUE(tenant_id, session_key) through _ensure_tenant_session_key_schema().
-- This file documents the target constraint and is safe to inspect/reapply by
-- operators after a manual restore.

ALTER TABLE sessions
  DROP CONSTRAINT IF EXISTS sessions_session_key_key;

ALTER TABLE sessions
  ADD CONSTRAINT sessions_tenant_session_key_key
  UNIQUE (tenant_id, session_key);

UPDATE _schema_version SET version = 30;
