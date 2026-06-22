-- Demo data for BI charts (safe to re-run)
INSERT INTO projects (id, code, name, description, status, progress_pct, start_date)
VALUES (
    '00000000-0000-0000-0000-000000000001',
    'DA-TPT-001',
    'Đường cao tốc Bắc Nam - Giai đoạn 1',
    'Dự án demo Tấn Phúc Tiến',
    'active',
    42.5,
    '2025-01-01'
) ON CONFLICT (code) DO UPDATE SET progress_pct = EXCLUDED.progress_pct;

-- BOQ items for charts
DELETE FROM boq_items WHERE project_id = '00000000-0000-0000-0000-000000000001';

INSERT INTO boq_items (project_id, category, work_item, unit, quantity, unit_price, total_amount, norm_code, progress_pct, completed_qty, is_group, level, sort_order) VALUES
('00000000-0000-0000-0000-000000000001', 'I. San lấp', 'San lấp nền đường', 'm3', 15000, 85000, 1275000000, 'AE.11111', 45, 6750, false, 1, 1),
('00000000-0000-0000-0000-000000000001', 'I. San lấp', 'Đào đắp đất thông thường', 'm3', 8000, 42000, 336000000, 'AE.22222', 60, 4800, false, 1, 2),
('00000000-0000-0000-0000-000000000001', 'II. Kết cấu', 'Đổ bê tông móng cầu M300', 'm3', 500, 1200000, 600000000, 'AF.33333', 20, 100, false, 1, 3),
('00000000-0000-0000-0000-000000000001', 'II. Kết cấu', 'Lắp dựng cốp pha cầu', 'm2', 2000, 180000, 360000000, 'AF.44444', 35, 700, false, 1, 4),
('00000000-0000-0000-0000-000000000001', 'III. Mặt đường', 'Thảm nhựa AC', 'm2', 12000, 95000, 1140000000, 'AG.55555', 15, 1800, false, 1, 5),
('00000000-0000-0000-0000-000000000001', 'III. Mặt đường', 'Rải đá dăm', 'm2', 12000, 45000, 540000000, 'AG.66666', 55, 6600, false, 1, 6);
