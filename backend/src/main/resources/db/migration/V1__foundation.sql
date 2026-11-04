-- Flyway is the sole schema authority. No invoice/account tables before their milestones.
CREATE TABLE app_metadata (
    id SMALLINT PRIMARY KEY CHECK (id = 1),
    instance_id UUID NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    schema_version INTEGER NOT NULL CHECK (schema_version >= 1),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO app_metadata (id, schema_version) VALUES (1, 1);
