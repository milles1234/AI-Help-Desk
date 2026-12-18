-- Enable pgvector extension for policy embeddings
CREATE EXTENSION IF NOT EXISTS vector;

-- Employees table
CREATE TABLE IF NOT EXISTS employees (
    employee_id VARCHAR(20) PRIMARY KEY,
    name        VARCHAR(120) NOT NULL,
    department  VARCHAR(80) NOT NULL,
    manager_id  VARCHAR(20) REFERENCES employees(employee_id),
    email       VARCHAR(160) UNIQUE NOT NULL,
    phone       VARCHAR(40) NOT NULL,
    salary      NUMERIC(12, 2) NOT NULL,
    role        VARCHAR(20) NOT NULL CHECK (role IN ('employee', 'hr', 'it_admin'))
);

-- Leave balances table
CREATE TABLE IF NOT EXISTS leave_balances (
    id          SERIAL PRIMARY KEY,
    employee_id VARCHAR(20) NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
    leave_type  VARCHAR(40) NOT NULL,
    total       INTEGER NOT NULL CHECK (total >= 0),
    used        INTEGER NOT NULL CHECK (used >= 0),
    UNIQUE (employee_id, leave_type)
);

-- IT assets table
CREATE TABLE IF NOT EXISTS it_assets (
    id            SERIAL PRIMARY KEY,
    employee_id   VARCHAR(20) NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
    device_type   VARCHAR(40) NOT NULL,
    model         VARCHAR(120) NOT NULL,
    serial_number VARCHAR(80) UNIQUE NOT NULL
);

-- Helpdesk tickets table
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id   VARCHAR(32) PRIMARY KEY,
    employee_id VARCHAR(20) NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
    category    VARCHAR(20) NOT NULL CHECK (category IN ('HR', 'IT', 'GENERAL')),
    summary     TEXT NOT NULL,
    priority    VARCHAR(20) NOT NULL DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    status      VARCHAR(20) NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'in_progress', 'resolved', 'closed')),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Policy document chunks for RAG (1536 dims matches text-embedding-3-small)
CREATE TABLE IF NOT EXISTS policy_chunks (
    id         SERIAL PRIMARY KEY,
    doc_name   VARCHAR(120) NOT NULL,
    section    VARCHAR(160) NOT NULL,
    category   VARCHAR(10) NOT NULL CHECK (category IN ('HR', 'IT')),
    content    TEXT NOT NULL,
    embedding  vector(1536) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_policy_chunks_embedding
    ON policy_chunks USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 10);

-- Read-only database role for the MCP server
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'readonly') THEN
        CREATE ROLE readonly WITH LOGIN PASSWORD 'password';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE helpdesk TO readonly;
GRANT USAGE ON SCHEMA public TO readonly;
GRANT SELECT ON employees, leave_balances, it_assets, tickets, policy_chunks TO readonly;
