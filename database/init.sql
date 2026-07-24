CREATE TABLE IF NOT EXISTS operation_records (
  id SERIAL PRIMARY KEY,
  module_name VARCHAR(120) NOT NULL,
  owner_name VARCHAR(80) NOT NULL,
  status VARCHAR(40) NOT NULL,
  metric VARCHAR(40) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS plots (
  id SERIAL PRIMARY KEY,
  code VARCHAR(50) UNIQUE NOT NULL,
  name VARCHAR(100) NOT NULL,
  area_sqm DOUBLE PRECISION NOT NULL CHECK (area_sqm > 0),
  soil_type VARCHAR(50) NOT NULL,
  sunlight VARCHAR(50) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'available',
  description TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS ix_plots_code ON plots(code);
CREATE INDEX IF NOT EXISTS ix_plots_status ON plots(status);

CREATE TABLE IF NOT EXISTS plot_applications (
  id SERIAL PRIMARY KEY,
  plot_id INTEGER NOT NULL REFERENCES plots(id),
  applicant_name VARCHAR(50) NOT NULL,
  applicant_phone VARCHAR(20) NOT NULL,
  intended_crops TEXT,
  remark TEXT,
  status VARCHAR(20) NOT NULL DEFAULT 'pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT uq_plot_applicant UNIQUE (plot_id, applicant_name, applicant_phone)
);

CREATE INDEX IF NOT EXISTS ix_plot_applications_plot_id ON plot_applications(plot_id);

INSERT INTO operation_records (module_name, owner_name, status, metric)
VALUES ('菜园地块认养与GIS展示', '运营组', 'ready', '100%')
ON CONFLICT DO NOTHING;

INSERT INTO plots (code, name, area_sqm, soil_type, sunlight, status, description) VALUES
('A-01', '阳光1号', 12.5, '壤土', '全日照', 'available', '靠近灌溉口，排水良好，适合叶菜类种植。'),
('A-02', '阳光2号', 15.0, '沙壤土', '全日照', 'available', '日照充足，适合番茄、辣椒等喜阳作物。'),
('A-03', '绿荫1号', 10.0, '黏壤土', '半日照', 'locked', '部分遮阴，适合耐阴蔬菜如生菜、菠菜。'),
('B-01', '沃土1号', 20.0, '腐殖土', '全日照', 'adopted', '土壤肥沃，已被认养，种植有机蔬菜。'),
('B-02', '沃土2号', 18.5, '壤土', '全日照', 'available', '面积较大，适合家庭联合认养。'),
('B-03', '清风1号', 8.0, '沙壤土', '半日照', 'adopted', '通风好，适合香草类植物。'),
('C-01', '雨露1号', 14.0, '壤土', '半日照', 'available', '靠近水源，浇水便利。'),
('C-02', '雨露2号', 11.0, '黏壤土', '全日照', 'locked', '土地平整，适合根茎类作物。')
ON CONFLICT (code) DO NOTHING;
