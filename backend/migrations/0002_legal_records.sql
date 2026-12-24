-- OT UNION legal records migration
-- Apply after the base schema exists. Review against the target PostgreSQL version before production.
CREATE TABLE IF NOT EXISTS legal_records (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    form_code VARCHAR(24) NOT NULL,
    form_name VARCHAR(200) NOT NULL,
    case_number VARCHAR(80),
    status VARCHAR(40) NOT NULL DEFAULT 'new',
    payload JSON NOT NULL DEFAULT '{}'::json,
    due_date TIMESTAMPTZ,
    deadline_approval VARCHAR(32) NOT NULL DEFAULT 'pending',
    approved_by VARCHAR(255),
    approved_at TIMESTAMPTZ,
    created_by VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_legal_records_tenant_id ON legal_records(tenant_id);
CREATE INDEX IF NOT EXISTS ix_legal_records_case_number ON legal_records(case_number);
CREATE INDEX IF NOT EXISTS ix_legal_tenant_code_created ON legal_records(tenant_id, form_code, created_at);
CREATE INDEX IF NOT EXISTS ix_legal_tenant_case ON legal_records(tenant_id, case_number);
