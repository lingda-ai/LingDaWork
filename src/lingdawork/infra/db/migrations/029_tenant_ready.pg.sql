-- 029: tenant-ready baseline (PostgreSQL).
--
-- Applied through _ensure_tenant_columns() by the migration runner; this file
-- documents the resulting schema and remains valid for external tooling.

ALTER TABLE agents ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE agents ADD COLUMN IF NOT EXISTS owner_id INTEGER;
ALTER TABLE agents ADD COLUMN IF NOT EXISTS visibility TEXT NOT NULL DEFAULT 'private';

ALTER TABLE channels ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE cron_jobs ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE cron_runs ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE sessions ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE threads ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE thread_messages ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE thread_history_projection ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE thread_shares ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';

ALTER TABLE connectors ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE connector_oauth_states ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';

ALTER TABLE knowledge_bases ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE knowledge_bases ADD COLUMN IF NOT EXISTS visibility TEXT NOT NULL DEFAULT 'private';
ALTER TABLE knowledge_base_members ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE knowledge_documents ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';

ALTER TABLE published_experts ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE skill_packages ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE bridge_connections ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE trajectory_events ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE usage_log ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE audit_log ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE hitl_pending ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';

ALTER TABLE user_group ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE user_group_member ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE resource_group_grant ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE user_invites ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE user_invite_redemptions ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';

ALTER TABLE care_push_records ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE proactive_care_config ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
ALTER TABLE profile_avatars ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';

CREATE INDEX IF NOT EXISTS idx_agents_tenant ON agents(tenant_id);
CREATE INDEX IF NOT EXISTS idx_channels_tenant ON channels(tenant_id);
CREATE INDEX IF NOT EXISTS idx_cron_jobs_tenant ON cron_jobs(tenant_id);
CREATE INDEX IF NOT EXISTS idx_cron_runs_tenant ON cron_runs(tenant_id);
CREATE INDEX IF NOT EXISTS idx_sessions_tenant ON sessions(tenant_id);
CREATE INDEX IF NOT EXISTS idx_threads_tenant ON threads(tenant_id);
CREATE INDEX IF NOT EXISTS idx_thread_messages_tenant ON thread_messages(tenant_id);
CREATE INDEX IF NOT EXISTS idx_thread_history_projection_tenant ON thread_history_projection(tenant_id);
CREATE INDEX IF NOT EXISTS idx_thread_shares_tenant ON thread_shares(tenant_id);
CREATE INDEX IF NOT EXISTS idx_connectors_tenant ON connectors(tenant_id);
CREATE INDEX IF NOT EXISTS idx_connector_oauth_states_tenant ON connector_oauth_states(tenant_id);
CREATE INDEX IF NOT EXISTS idx_knowledge_bases_tenant ON knowledge_bases(tenant_id);
CREATE INDEX IF NOT EXISTS idx_knowledge_base_members_tenant ON knowledge_base_members(tenant_id);
CREATE INDEX IF NOT EXISTS idx_knowledge_documents_tenant ON knowledge_documents(tenant_id);
CREATE INDEX IF NOT EXISTS idx_published_experts_tenant ON published_experts(tenant_id);
CREATE INDEX IF NOT EXISTS idx_skill_packages_tenant ON skill_packages(tenant_id);
CREATE INDEX IF NOT EXISTS idx_bridge_connections_tenant ON bridge_connections(tenant_id);
CREATE INDEX IF NOT EXISTS idx_trajectory_events_tenant ON trajectory_events(tenant_id);
CREATE INDEX IF NOT EXISTS idx_usage_log_tenant ON usage_log(tenant_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_tenant ON audit_log(tenant_id);
CREATE INDEX IF NOT EXISTS idx_hitl_pending_tenant ON hitl_pending(tenant_id);
CREATE INDEX IF NOT EXISTS idx_user_group_tenant ON user_group(tenant_id);
CREATE INDEX IF NOT EXISTS idx_user_group_member_tenant ON user_group_member(tenant_id);
CREATE INDEX IF NOT EXISTS idx_resource_group_grant_tenant ON resource_group_grant(tenant_id);
CREATE INDEX IF NOT EXISTS idx_user_invites_tenant ON user_invites(tenant_id);
CREATE INDEX IF NOT EXISTS idx_user_invite_redemptions_tenant ON user_invite_redemptions(tenant_id);
CREATE INDEX IF NOT EXISTS idx_care_push_records_tenant ON care_push_records(tenant_id);
CREATE INDEX IF NOT EXISTS idx_proactive_care_config_tenant ON proactive_care_config(tenant_id);
CREATE INDEX IF NOT EXISTS idx_profile_avatars_tenant ON profile_avatars(tenant_id);

UPDATE _schema_version SET version = 29;
