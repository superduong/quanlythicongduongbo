-- Phase 1: Analytics marts (semantic layer foundation)
CREATE SCHEMA IF NOT EXISTS analytics;

-- BOQ progress by category
CREATE OR REPLACE VIEW analytics.v_boq_progress_by_category AS
SELECT
    p.id AS project_id,
    p.name AS project_name,
    COALESCE(b.category, 'Khác') AS category,
    COUNT(*) AS item_count,
    ROUND(AVG(COALESCE(b.progress_pct, 0))::numeric, 2) AS avg_progress_pct,
    ROUND(SUM(COALESCE(b.total_amount, 0))::numeric, 2) AS total_amount,
    ROUND(SUM(COALESCE(b.completed_qty, 0))::numeric, 2) AS completed_qty
FROM projects p
LEFT JOIN boq_items b ON b.project_id = p.id AND b.is_group = false
GROUP BY p.id, p.name, COALESCE(b.category, 'Khác');

-- Delayed work items (actual < 80% when expected high, or progress < 50% with quantity)
CREATE OR REPLACE VIEW analytics.v_delayed_work_items AS
SELECT
    b.project_id,
    b.id AS boq_item_id,
    COALESCE(b.category, 'Khác') AS category,
    b.work_item,
    COALESCE(b.progress_pct, 0) AS actual_pct,
    CASE
        WHEN COALESCE(b.progress_pct, 0) < 30 THEN 80
        WHEN COALESCE(b.progress_pct, 0) < 50 THEN 70
        ELSE 60
    END AS planned_pct,
    GREATEST(
        CASE
            WHEN COALESCE(b.progress_pct, 0) < 30 THEN 80
            WHEN COALESCE(b.progress_pct, 0) < 50 THEN 70
            ELSE 60
        END - COALESCE(b.progress_pct, 0),
        0
    ) AS delay_pct
FROM boq_items b
WHERE b.is_group = false
  AND COALESCE(b.progress_pct, 0) < 50
  AND b.quantity IS NOT NULL;

-- Material stock vs minimum
CREATE OR REPLACE VIEW analytics.v_material_stock_status AS
SELECT
    m.id AS material_id,
    m.code,
    m.name AS material_name,
    m.category,
    m.unit,
    COALESCE(SUM(ib.remaining_qty), 0) AS stock_qty,
    COALESCE(m.min_stock, 0) AS min_stock,
    GREATEST(COALESCE(m.min_stock, 0) - COALESCE(SUM(ib.remaining_qty), 0), 0) AS shortage_qty,
    CASE
        WHEN COALESCE(SUM(ib.remaining_qty), 0) <= COALESCE(m.min_stock, 0) THEN 'critical'
        WHEN COALESCE(SUM(ib.remaining_qty), 0) <= COALESCE(m.min_stock, 0) * 1.2 THEN 'warning'
        ELSE 'ok'
    END AS status
FROM materials m
LEFT JOIN inventory_batches ib ON ib.material_id = m.id AND ib.remaining_qty > 0
GROUP BY m.id, m.code, m.name, m.category, m.unit, m.min_stock;

-- Project KPI summary
CREATE OR REPLACE VIEW analytics.v_project_kpi AS
SELECT
    p.id AS project_id,
    p.code,
    p.name,
    p.status,
    COALESCE(p.progress_pct, 0) AS progress_pct,
    (SELECT COUNT(*) FROM boq_items bi WHERE bi.project_id = p.id AND bi.is_group = false) AS boq_items,
    (SELECT COUNT(*) FROM analytics.v_delayed_work_items d WHERE d.project_id = p.id) AS delayed_items,
    (SELECT COUNT(*) FROM analytics.v_material_stock_status s WHERE s.status IN ('critical', 'warning')) AS material_alerts
FROM projects p;
