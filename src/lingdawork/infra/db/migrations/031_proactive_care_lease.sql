-- One proactive-care push at a time per agent across replicas.
CREATE TABLE IF NOT EXISTS proactive_care_leases (
  tenant_id TEXT NOT NULL DEFAULT 'default',
  agent_id TEXT NOT NULL,
  owner TEXT,
  token TEXT,
  until BIGINT,
  PRIMARY KEY (tenant_id, agent_id)
);
UPDATE _schema_version SET version = 31;
