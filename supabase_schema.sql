-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Companies Table
CREATE TABLE companies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    caen_code TEXT,
    cui TEXT,
    reg_com TEXT,
    address TEXT,
    description TEXT,
    created_by UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Committee Members
CREATE TABLE committee_members (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    role TEXT NOT NULL, -- evaluator, medic, coordonator
    qualification TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Risk Components (Nomenclator)
CREATE TABLE risk_components (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    "order" INTEGER DEFAULT 0
);

-- Risk Types
CREATE TABLE risk_types (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    component_id UUID NOT NULL REFERENCES risk_components(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    description TEXT,
    UNIQUE(component_id, name)
);

-- Measure Types
CREATE TABLE measure_types (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL UNIQUE,
    description TEXT
);

-- Risk Matrix
CREATE TABLE risk_matrix (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    severity INTEGER NOT NULL CHECK (severity >= 1 AND severity <= 7),
    probability INTEGER NOT NULL CHECK (probability >= 1 AND probability <= 7),
    risk_value INTEGER NOT NULL CHECK (risk_value >= 1 AND risk_value <= 7),
    UNIQUE(severity, probability)
);

-- Workplaces
CREATE TABLE workplaces (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    location TEXT,
    workers_count INTEGER DEFAULT 1,
    hours_per_day INTEGER DEFAULT 8,
    sector TEXT,
    code TEXT,
    environment_description TEXT,
    tasks_description TEXT,
    equipment_description TEXT,
    worker_description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Risk Factors
CREATE TABLE risk_factors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workplace_id UUID NOT NULL REFERENCES workplaces(id) ON DELETE CASCADE,
    component_id UUID NOT NULL REFERENCES risk_components(id) ON DELETE RESTRICT,
    risk_type_id UUID NOT NULL REFERENCES risk_types(id) ON DELETE RESTRICT,
    description TEXT NOT NULL,
    severity INTEGER NOT NULL CHECK (severity >= 1 AND severity <= 7),
    probability INTEGER NOT NULL CHECK (probability >= 1 AND probability <= 7),
    risk_value INTEGER NOT NULL CHECK (risk_value >= 1 AND risk_value <= 7),
    order_index INTEGER DEFAULT 0,
    created_by UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Measures
CREATE TABLE measures (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    risk_factor_id UUID NOT NULL REFERENCES risk_factors(id) ON DELETE CASCADE,
    measure_type_id UUID NOT NULL REFERENCES measure_types(id) ON DELETE RESTRICT,
    description TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'proposed', -- proposed, implemented, verified
    responsible TEXT,
    due_date DATE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Checklists
CREATE TABLE checklists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    description TEXT,
    created_by UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Checklist Items
CREATE TABLE checklist_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    checklist_id UUID NOT NULL REFERENCES checklists(id) ON DELETE CASCADE,
    component_id UUID NOT NULL REFERENCES risk_components(id) ON DELETE RESTRICT,
    risk_type_id UUID NOT NULL REFERENCES risk_types(id) ON DELETE RESTRICT,
    description TEXT NOT NULL,
    default_severity INTEGER DEFAULT 3,
    default_probability INTEGER DEFAULT 3
);

-- Reports
CREATE TABLE reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    workplace_id UUID REFERENCES workplaces(id) ON DELETE CASCADE,
    report_type TEXT NOT NULL, -- workplace, company
    global_risk DECIMAL(4,2),
    pdf_url TEXT,
    version INTEGER DEFAULT 1,
    created_by UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS Policies
ALTER TABLE companies ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage their own companies" ON companies
    USING (auth.uid() = created_by)
    WITH CHECK (auth.uid() = created_by);

-- Seed Data for Risk Matrix
INSERT INTO risk_matrix (severity, probability, risk_value) VALUES
(1, 1, 1), (1, 2, 1), (1, 3, 1), (1, 4, 1), (1, 5, 1), (1, 6, 1), (1, 7, 2),
(2, 1, 1), (2, 2, 2), (2, 3, 2), (2, 4, 2), (2, 5, 3), (2, 6, 3), (2, 7, 3),
(3, 1, 2), (3, 2, 2), (3, 3, 3), (3, 4, 3), (3, 5, 4), (3, 6, 4), (3, 7, 4),
(4, 1, 2), (4, 2, 3), (4, 3, 4), (4, 4, 4), (4, 5, 5), (4, 6, 5), (4, 7, 5),
(5, 1, 3), (5, 2, 4), (5, 3, 4), (5, 4, 5), (5, 5, 5), (5, 6, 6), (5, 7, 6),
(6, 1, 3), (6, 2, 4), (6, 3, 5), (6, 4, 6), (6, 5, 6), (6, 6, 7), (6, 7, 7),
(7, 1, 3), (7, 2, 4), (7, 3, 5), (7, 4, 6), (7, 5, 7), (7, 6, 7), (7, 7, 7);

-- Seed Data for Risk Components
INSERT INTO risk_components (name, "order") VALUES
('Executant', 1),
('Sarcina de munca', 2),
('Mijloace de productie', 3),
('Mediul de munca', 4);
