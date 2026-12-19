-- 030: make session keys unique per tenant.
--
-- 001 created ``sessions.session_key TEXT NOT NULL UNIQUE``. Deterministic
-- keys such as ``web:alice`` collide between tenants. The migration runner
-- rebuilds the SQLite table and swaps the PostgreSQL constraint through
-- _ensure_tenant_session_key_schema(); this file documents the target schema.

CREATE UNIQUE INDEX IF NOT EXISTS idx_sessions_tenant_session_key
  ON sessions(tenant_id, session_key);

UPDATE _schema_version SET version = 30;
