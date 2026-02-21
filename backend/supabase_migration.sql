-- Run this in your Supabase SQL Editor (https://supabase.com/dashboard → SQL Editor)
-- This creates all tables needed for ASGARD AI

CREATE TABLE IF NOT EXISTS projects (
    id              TEXT PRIMARY KEY,
    idea            TEXT NOT NULL,
    target_customer TEXT,
    stage           TEXT,
    links           TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS versions (
    id              SERIAL PRIMARY KEY,
    project_id      TEXT NOT NULL REFERENCES projects(id),
    version         INTEGER NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    yc_ready_score  INTEGER NOT NULL DEFAULT 0,
    score_breakdown TEXT NOT NULL,
    data            TEXT NOT NULL,
    UNIQUE(project_id, version)
);

CREATE TABLE IF NOT EXISTS messages (
    id              SERIAL PRIMARY KEY,
    project_id      TEXT NOT NULL REFERENCES projects(id),
    version         INTEGER NOT NULL,
    channel         TEXT NOT NULL,
    status          TEXT NOT NULL,
    message_id      TEXT,
    audio_url       TEXT,
    reason          TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tool_events (
    id              SERIAL PRIMARY KEY,
    project_id      TEXT,
    version         INTEGER,
    tool_name       TEXT NOT NULL,
    event_type      TEXT NOT NULL,
    duration_ms     INTEGER,
    payload         TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_versions_project ON versions(project_id);
CREATE INDEX IF NOT EXISTS idx_messages_project ON messages(project_id);
CREATE INDEX IF NOT EXISTS idx_tool_events_project ON tool_events(project_id);

-- Enable Row Level Security (optional, recommended for production)
-- ALTER TABLE projects ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE versions ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE tool_events ENABLE ROW LEVEL SECURITY;
