-- 保留原有运营记录表，兼容 /overview 相关历史逻辑
CREATE TABLE IF NOT EXISTS operation_records (
  id SERIAL PRIMARY KEY,
  module_name VARCHAR(120) NOT NULL,
  owner_name VARCHAR(80) NOT NULL,
  status VARCHAR(40) NOT NULL,
  metric VARCHAR(40) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO operation_records (module_name, owner_name, status, metric)
VALUES ('菜园地块认养与GIS展示', '运营组', 'ready', '100%');

-- 菜园地块表：面积统一使用平方米（area_sqm），状态值 available / locked / adopted
CREATE TABLE IF NOT EXISTS plots (
  id SERIAL PRIMARY KEY,
  code VARCHAR(40) NOT NULL UNIQUE,
  name VARCHAR(120) NOT NULL,
  area_sqm DOUBLE PRECISION NOT NULL CHECK (area_sqm > 0),
  soil_type VARCHAR(60) NOT NULL,
  sunlight VARCHAR(60) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'available'
    CHECK (status IN ('available', 'locked', 'adopted')),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 地块认养申请表：同一地块同一居民不能重复申请
CREATE TABLE IF NOT EXISTS plot_adoptions (
  id SERIAL PRIMARY KEY,
  plot_id INTEGER NOT NULL REFERENCES plots(id) ON DELETE CASCADE,
  resident_name VARCHAR(80) NOT NULL,
  contact VARCHAR(80),
  note VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT uq_plot_adoption_resident UNIQUE (plot_id, resident_name)
);

-- 种子地块数据（面积单位：平方米），覆盖三种状态
INSERT INTO plots (code, name, area_sqm, soil_type, sunlight, status)
VALUES
  ('A-01', '向阳一号地', 25.0, '壤土', '全日照', 'available'),
  ('A-02', '向阳二号地', 18.5, '砂壤土', '全日照', 'available'),
  ('B-01', '溪畔一号地', 32.0, '黏土', '半日照', 'locked'),
  ('B-02', '溪畔二号地', 20.0, '壤土', '半日照', 'adopted'),
  ('C-01', '林荫一号地', 15.0, '腐殖土', '散射光', 'available')
ON CONFLICT (code) DO NOTHING;
