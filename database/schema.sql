-- Road Construction PM Platform - PostgreSQL Schema
-- Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- =============================================================================
-- USERS & RBAC
-- =============================================================================
CREATE TYPE user_role AS ENUM (
    'admin', 'project_manager', 'site_engineer', 'warehouse_keeper', 'viewer'
);

CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email           VARCHAR(255) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    full_name       VARCHAR(255) NOT NULL,
    phone           VARCHAR(20),
    role            user_role NOT NULL DEFAULT 'viewer',
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE permissions (
    id          SERIAL PRIMARY KEY,
    code        VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE role_permissions (
    role        user_role NOT NULL,
    permission_id INT NOT NULL REFERENCES permissions(id),
    PRIMARY KEY (role, permission_id)
);

CREATE TABLE project_members (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id  UUID NOT NULL,
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role        user_role NOT NULL,
    joined_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (project_id, user_id)
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_project_members_project ON project_members(project_id);

-- =============================================================================
-- PROJECTS
-- =============================================================================
CREATE TYPE project_status AS ENUM ('planning', 'active', 'paused', 'completed', 'cancelled');

CREATE TABLE projects (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code            VARCHAR(50) NOT NULL UNIQUE,
    name            VARCHAR(500) NOT NULL,
    description     TEXT,
    location        VARCHAR(500),
    start_date      DATE,
    end_date        DATE,
    budget          NUMERIC(18, 2),
    status          project_status NOT NULL DEFAULT 'planning',
    progress_pct    NUMERIC(5, 2) DEFAULT 0,
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_projects_status ON projects(status);
CREATE INDEX idx_projects_code ON projects(code);

-- =============================================================================
-- BOQ (Bill of Quantities)
-- =============================================================================
CREATE TABLE boq_imports (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id      UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    file_name       VARCHAR(500) NOT NULL,
    file_path       VARCHAR(1000) NOT NULL,
    sheet_count     INT DEFAULT 1,
    status          VARCHAR(50) NOT NULL DEFAULT 'pending',
    total_items     INT DEFAULT 0,
    error_message   TEXT,
    ai_structure    JSONB,
    imported_by     UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at    TIMESTAMPTZ
);

CREATE TABLE boq_items (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id      UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    import_id       UUID REFERENCES boq_imports(id) ON DELETE SET NULL,
    parent_id       UUID REFERENCES boq_items(id) ON DELETE CASCADE,
    level           INT NOT NULL DEFAULT 0,
    sort_order      INT NOT NULL DEFAULT 0,
    item_code       VARCHAR(100),
    category        VARCHAR(500),          -- Hạng mục
    work_item       VARCHAR(1000) NOT NULL, -- Công tác
    unit            VARCHAR(50),            -- Đơn vị
    quantity        NUMERIC(18, 4),
    unit_price      NUMERIC(18, 2),
    total_amount    NUMERIC(18, 2),
    norm_code       VARCHAR(100),           -- Mã định mức
    progress_pct    NUMERIC(5, 2) DEFAULT 0,
    completed_qty   NUMERIC(18, 4) DEFAULT 0,
    cell_style      JSONB,                  -- merge, color, format
    row_metadata    JSONB,                  -- Excel row ref, sheet name
    is_group        BOOLEAN DEFAULT FALSE,
    ai_normalized   VARCHAR(1000),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_boq_items_project ON boq_items(project_id);
CREATE INDEX idx_boq_items_parent ON boq_items(parent_id);
CREATE INDEX idx_boq_items_import ON boq_items(import_id);
CREATE INDEX idx_boq_items_search ON boq_items USING gin(work_item gin_trgm_ops);

-- =============================================================================
-- WORK LOGS (partitioned by month)
-- =============================================================================
CREATE TABLE work_logs (
    id              UUID NOT NULL DEFAULT uuid_generate_v4(),
    project_id      UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    log_date        DATE NOT NULL,
    title           VARCHAR(500),
    content         TEXT,
    weather         VARCHAR(100),
    temperature     NUMERIC(5, 1),
    gps_lat         NUMERIC(10, 7),
    gps_lng         NUMERIC(10, 7),
    gps_address     VARCHAR(500),
    ai_generated    BOOLEAN DEFAULT FALSE,
    ai_content      TEXT,
    status          VARCHAR(50) DEFAULT 'draft',
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (id, log_date)
) PARTITION BY RANGE (log_date);

-- Create partitions (example for 2025-2026)
CREATE TABLE work_logs_2025_01 PARTITION OF work_logs
    FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');
CREATE TABLE work_logs_2025_02 PARTITION OF work_logs
    FOR VALUES FROM ('2025-02-01') TO ('2025-03-01');
CREATE TABLE work_logs_default PARTITION OF work_logs DEFAULT;

CREATE TABLE work_progress (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    work_log_id     UUID NOT NULL,
    log_date        DATE NOT NULL,
    boq_item_id     UUID NOT NULL REFERENCES boq_items(id),
    progress_pct    NUMERIC(5, 2) NOT NULL,
    quantity_done   NUMERIC(18, 4),
    notes           TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY (work_log_id, log_date) REFERENCES work_logs(id, log_date) ON DELETE CASCADE
);

CREATE TABLE work_log_images (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    work_log_id     UUID NOT NULL,
    log_date        DATE NOT NULL,
    file_path       VARCHAR(1000) NOT NULL,
    thumbnail_path  VARCHAR(1000),
    caption         TEXT,
    gps_lat         NUMERIC(10, 7),
    gps_lng         NUMERIC(10, 7),
    file_size       INT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY (work_log_id, log_date) REFERENCES work_logs(id, log_date) ON DELETE CASCADE
);

CREATE INDEX idx_work_logs_project_date ON work_logs(project_id, log_date DESC);

-- =============================================================================
-- INVENTORY
-- =============================================================================
CREATE TYPE transaction_type AS ENUM ('inbound', 'outbound', 'transfer', 'adjustment');
CREATE TYPE valuation_method AS ENUM ('fifo', 'lifo');

CREATE TABLE warehouses (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id      UUID REFERENCES projects(id),
    code            VARCHAR(50) NOT NULL,
    name            VARCHAR(255) NOT NULL,
    location        VARCHAR(500),
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE materials (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code            VARCHAR(50) NOT NULL UNIQUE,
    name            VARCHAR(255) NOT NULL,
    category        VARCHAR(100),  -- cement, stone, sand, asphalt, steel
    unit            VARCHAR(50) NOT NULL,
    norm_per_unit   NUMERIC(18, 4),
    min_stock       NUMERIC(18, 4) DEFAULT 0,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE equipment (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code            VARCHAR(50) NOT NULL UNIQUE,
    name            VARCHAR(255) NOT NULL,
    type            VARCHAR(100),
    status          VARCHAR(50) DEFAULT 'available',
    warehouse_id    UUID REFERENCES warehouses(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE inventory_batches (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    material_id     UUID NOT NULL REFERENCES materials(id),
    warehouse_id    UUID NOT NULL REFERENCES warehouses(id),
    batch_no        VARCHAR(100) NOT NULL,
    quantity        NUMERIC(18, 4) NOT NULL,
    remaining_qty   NUMERIC(18, 4) NOT NULL,
    unit_cost       NUMERIC(18, 2),
    received_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at      TIMESTAMPTZ
);

CREATE TABLE inventory_transactions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    transaction_no  VARCHAR(50) NOT NULL UNIQUE,
    type            transaction_type NOT NULL,
    material_id     UUID NOT NULL REFERENCES materials(id),
    warehouse_id    UUID NOT NULL REFERENCES warehouses(id),
    to_warehouse_id UUID REFERENCES warehouses(id),
    batch_id        UUID REFERENCES inventory_batches(id),
    quantity        NUMERIC(18, 4) NOT NULL,
    unit_cost       NUMERIC(18, 2),
    boq_item_id     UUID REFERENCES boq_items(id),
    project_id      UUID REFERENCES projects(id),
    notes           TEXT,
    idempotency_key VARCHAR(100) UNIQUE,
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_inv_tx_warehouse ON inventory_transactions(warehouse_id, created_at DESC);
CREATE INDEX idx_inv_batches_material ON inventory_batches(material_id, warehouse_id);

-- =============================================================================
-- AI & MEDIA
-- =============================================================================
CREATE TABLE ai_reports (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id      UUID NOT NULL REFERENCES projects(id),
    report_type     VARCHAR(50) NOT NULL,
    title           VARCHAR(500),
    content         JSONB NOT NULL,
    agent_used      VARCHAR(100),
    prompt_version  VARCHAR(50),
    trace_id        VARCHAR(100),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ai_chat_sessions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id      UUID REFERENCES projects(id),
    user_id         UUID NOT NULL REFERENCES users(id),
    title           VARCHAR(500),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ai_chat_messages (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id      UUID NOT NULL REFERENCES ai_chat_sessions(id) ON DELETE CASCADE,
    role            VARCHAR(20) NOT NULL,
    content         TEXT NOT NULL,
    tool_calls      JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE images (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type     VARCHAR(50) NOT NULL,
    entity_id       UUID NOT NULL,
    bucket          VARCHAR(100) NOT NULL,
    object_key      VARCHAR(500) NOT NULL,
    mime_type       VARCHAR(100),
    file_size       INT,
    metadata        JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- AUDIT LOGS (partitioned)
-- =============================================================================
CREATE TABLE audit_logs (
    id              UUID NOT NULL DEFAULT uuid_generate_v4(),
    user_id         UUID REFERENCES users(id),
    action          VARCHAR(100) NOT NULL,
    entity_type     VARCHAR(100) NOT NULL,
    entity_id       UUID,
    old_value       JSONB,
    new_value       JSONB,
    ip_address      INET,
    user_agent      TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at);

CREATE TABLE audit_logs_default PARTITION OF audit_logs DEFAULT;

CREATE INDEX idx_audit_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_user ON audit_logs(user_id, created_at DESC);
