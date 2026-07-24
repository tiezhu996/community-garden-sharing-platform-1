CREATE TABLE IF NOT EXISTS operation_records (
  id SERIAL PRIMARY KEY,
  module_name VARCHAR(120) NOT NULL,
  owner_name VARCHAR(80) NOT NULL,
  status VARCHAR(40) NOT NULL,
  metric VARCHAR(40) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO operation_records (module_name, owner_name, status, metric)
VALUES ('菜园地块认养与GIS展示', '运营组', 'ready', '100%')
ON CONFLICT DO NOTHING;

CREATE TABLE IF NOT EXISTS plots (
  id SERIAL PRIMARY KEY,
  code VARCHAR(40) NOT NULL UNIQUE,
  name VARCHAR(120) NOT NULL,
  area_sqm NUMERIC(10,2) NOT NULL,
  soil_type VARCHAR(60) NOT NULL,
  sunlight VARCHAR(60) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'available',
  location_desc VARCHAR(200),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT plots_status_check CHECK (status IN ('available', 'locked', 'adopted')),
  CONSTRAINT plots_area_positive CHECK (area_sqm > 0)
);

CREATE TABLE IF NOT EXISTS plot_applications (
  id SERIAL PRIMARY KEY,
  application_no VARCHAR(40) NOT NULL UNIQUE,
  plot_id INTEGER NOT NULL REFERENCES plots(id) ON DELETE CASCADE,
  applicant_name VARCHAR(80) NOT NULL,
  applicant_phone VARCHAR(40) NOT NULL,
  intended_crops VARCHAR(200),
  remark VARCHAR(500),
  status VARCHAR(20) NOT NULL DEFAULT 'pending',
  reviewer_name VARCHAR(80),
  review_comment VARCHAR(500),
  reviewed_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT applications_status_check CHECK (status IN ('pending', 'approved', 'rejected')),
  CONSTRAINT applications_uniqueness UNIQUE (plot_id, applicant_name, applicant_phone)
);

CREATE TABLE IF NOT EXISTS plot_review_logs (
  id SERIAL PRIMARY KEY,
  application_id INTEGER NOT NULL REFERENCES plot_applications(id) ON DELETE CASCADE,
  plot_id INTEGER NOT NULL REFERENCES plots(id) ON DELETE CASCADE,
  action VARCHAR(20) NOT NULL,
  reviewer_name VARCHAR(80) NOT NULL,
  review_comment VARCHAR(500),
  from_status VARCHAR(20),
  to_status VARCHAR(20),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT review_logs_action_check CHECK (action IN ('approve', 'reject'))
);

CREATE INDEX IF NOT EXISTS idx_plots_status ON plots(status);
CREATE INDEX IF NOT EXISTS idx_applications_plot_id ON plot_applications(plot_id);
CREATE INDEX IF NOT EXISTS idx_applications_status ON plot_applications(status);
CREATE INDEX IF NOT EXISTS idx_applications_no ON plot_applications(application_no);
CREATE INDEX IF NOT EXISTS idx_review_logs_application_id ON plot_review_logs(application_id);
CREATE INDEX IF NOT EXISTS idx_review_logs_plot_id ON plot_review_logs(plot_id);

INSERT INTO plots (code, name, area_sqm, soil_type, sunlight, status, location_desc) VALUES
  ('P-A01', '东区阳光畦 A01', 25.50, '壤土', '全日照', 'available', '园区东侧，靠近灌溉主管'),
  ('P-A02', '东区阳光畦 A02', 30.00, '砂壤土', '全日照', 'available', '园区东侧，排水良好'),
  ('P-B01', '西区半阴畦 B01', 18.00, '黏土', '半日照', 'available', '园区西侧，午后有遮阴'),
  ('P-B02', '西区半阴畦 B02', 22.50, '壤土', '半日照', 'locked', '园区西侧，已被预约锁定'),
  ('P-C01', '南区香草园 C01', 15.00, '腐殖土', '散射光', 'adopted', '园区南侧，适合香草类'),
  ('P-C02', '南区香草园 C02', 20.00, '腐殖土', '全日照', 'available', '园区南侧，土壤肥沃'),
  ('P-D01', '北区果树带 D01', 45.00, '壤土', '全日照', 'adopted', '园区北侧，大规格地块'),
  ('P-D02', '北区果树带 D02', 40.00, '砂壤土', '全日照', 'available', '园区北侧，适合藤蔓作物')
ON CONFLICT (code) DO NOTHING;
