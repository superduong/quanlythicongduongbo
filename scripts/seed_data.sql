-- Seed materials for road construction
INSERT INTO materials (code, name, category, unit, norm_per_unit, min_stock) VALUES
('CEM-PCB40', 'Xi măng PCB40', 'cement', 'tấn', 0.35, 50),
('STONE-1x2', 'Đá 1x2', 'stone', 'm3', 0.8, 100),
('SAND-YELLOW', 'Cát vàng', 'sand', 'm3', 0.5, 150),
('ASP-60-70', 'Nhựa đường 60/70', 'asphalt', 'tấn', 0.05, 20),
('STEEL-D10', 'Thép D10', 'steel', 'tấn', 0.08, 30)
ON CONFLICT (code) DO NOTHING;

INSERT INTO permissions (code, description) VALUES
('project:read', 'View projects'),
('project:write', 'Edit projects'),
('boq:read', 'View BOQ'),
('boq:write', 'Edit BOQ'),
('worklog:write', 'Create worklogs'),
('inventory:write', 'Manage inventory'),
('ai:use', 'Use AI assistant')
ON CONFLICT (code) DO NOTHING;
