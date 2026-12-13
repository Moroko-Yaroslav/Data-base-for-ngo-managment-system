CREATE TABLE IF NOT EXISTS projects (
  project_id SERIAL PRIMARY KEY,
  project_name VARCHAR(150) NOT NULL UNIQUE,
  description TEXT,
  start_date DATE,
  end_date DATE,
  status VARCHAR(30) NOT NULL DEFAULT 'planned',
  budget NUMERIC(12,2),
  CONSTRAINT ck_project_dates CHECK (end_date IS NULL OR start_date IS NULL OR end_date >= start_date),
  CONSTRAINT ck_project_budget CHECK (budget IS NULL OR budget >= 0)
);
CREATE TABLE IF NOT EXISTS members (
  member_id SERIAL PRIMARY KEY,
  first_name VARCHAR(100) NOT NULL,
  last_name VARCHAR(100) NOT NULL,
  middle_name VARCHAR(100),
  position VARCHAR(150),
  login VARCHAR(100) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(30) NOT NULL DEFAULT 'viewer' CHECK (role IN ('admin','editor','viewer')),
  email VARCHAR(255) UNIQUE,
  phone VARCHAR(30),
  joined_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS project_members (
  project_member_id SERIAL PRIMARY KEY,
  project_id INTEGER NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
  member_id INTEGER NOT NULL REFERENCES members(member_id) ON DELETE CASCADE,
  participation_date DATE NOT NULL DEFAULT CURRENT_DATE,
  CONSTRAINT uq_project_member UNIQUE(project_id, member_id)
);
CREATE TABLE IF NOT EXISTS permissions (
  permission_id SERIAL PRIMARY KEY,
  permission_name VARCHAR(100) NOT NULL UNIQUE,
  description TEXT
);
CREATE TABLE IF NOT EXISTS member_permissions (
  member_permission_id SERIAL PRIMARY KEY,
  member_id INTEGER NOT NULL REFERENCES members(member_id) ON DELETE CASCADE,
  permission_id INTEGER NOT NULL REFERENCES permissions(permission_id) ON DELETE CASCADE,
  granted_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT uq_member_permission UNIQUE(member_id, permission_id)
);
CREATE TABLE IF NOT EXISTS veterans (
  veteran_id SERIAL PRIMARY KEY,
  first_name VARCHAR(100) NOT NULL,
  last_name VARCHAR(100) NOT NULL,
  middle_name VARCHAR(100),
  contact_info TEXT,
  birth_date DATE,
  phone VARCHAR(30),
  address TEXT,
  veteran_status VARCHAR(50) NOT NULL DEFAULT 'registered'
);
CREATE TABLE IF NOT EXISTS project_veterans (
  project_veteran_id SERIAL PRIMARY KEY,
  project_id INTEGER NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
  veteran_id INTEGER NOT NULL REFERENCES veterans(veteran_id) ON DELETE CASCADE,
  enrolled_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  inclusion_status VARCHAR(30) NOT NULL DEFAULT 'active',
  CONSTRAINT uq_project_veteran UNIQUE(project_id, veteran_id)
);
CREATE TABLE IF NOT EXISTS assistance (
  assistance_id SERIAL PRIMARY KEY,
  project_id INTEGER NOT NULL,
  veteran_id INTEGER NOT NULL,
  assistance_type VARCHAR(150) NOT NULL,
  description TEXT,
  assistance_datetime TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  provider_id INTEGER REFERENCES members(member_id) ON DELETE SET NULL,
  notes TEXT,
  amount NUMERIC(12,2) CHECK (amount IS NULL OR amount >= 0),
  status VARCHAR(30) NOT NULL DEFAULT 'provided',
  CONSTRAINT fk_assistance_project_veteran FOREIGN KEY(project_id, veteran_id)
    REFERENCES project_veterans(project_id, veteran_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS ix_projects_status ON projects(status);
CREATE INDEX IF NOT EXISTS ix_project_members_member ON project_members(member_id);
CREATE INDEX IF NOT EXISTS ix_member_permissions_permission ON member_permissions(permission_id);
CREATE INDEX IF NOT EXISTS ix_veterans_last_name ON veterans(last_name);
CREATE INDEX IF NOT EXISTS ix_project_veterans_veteran ON project_veterans(veteran_id);
CREATE INDEX IF NOT EXISTS ix_assistance_datetime ON assistance(assistance_datetime DESC);
CREATE INDEX IF NOT EXISTS ix_assistance_project_veteran ON assistance(project_id, veteran_id);

-- Додаткова перевірка дат на рівні БД.
CREATE OR REPLACE FUNCTION check_project_dates() RETURNS TRIGGER AS $$
BEGIN
  IF NEW.start_date IS NOT NULL AND NEW.end_date IS NOT NULL AND NEW.end_date < NEW.start_date THEN
    RAISE EXCEPTION 'Дата завершення проєкту не може бути раніше дати початку';
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_check_project_dates ON projects;
CREATE TRIGGER trg_check_project_dates BEFORE INSERT OR UPDATE ON projects
FOR EACH ROW EXECUTE FUNCTION check_project_dates();

-- Демонстраційні представлення для звітності.
CREATE OR REPLACE VIEW v_project_assistance_summary AS
SELECT p.project_id, p.project_name, COUNT(a.assistance_id) AS assistance_count,
       COALESCE(SUM(a.amount), 0) AS total_amount
FROM projects p
LEFT JOIN assistance a ON a.project_id = p.project_id
GROUP BY p.project_id, p.project_name;
