-- Q01 | Check order uniqueness and calendar/site keys
SELECT COUNT(*) n,COUNT(DISTINCT order_key) ids,SUM(d.day IS NULL OR s.site IS NULL OR u.unit_key IS NULL) unmatched,
 SUM(minutes IS NULL) missing_minutes,SUM(end_at<start_at) reversed,SUM(minutes=0) zero_minutes
FROM fact_service_orders o LEFT JOIN dim_date d USING(day) LEFT JOIN dim_site s USING(site) LEFT JOIN dim_unit u USING(unit_key);
-- Q02 | Reconcile source dollars to the two parts streams
SELECT COUNT(*) n,SUM(flag) flagged,SUM(delta) net_gap,COUNT(DISTINCT day) months FROM fact_issues;
-- Q03 | Count mentions separately from unique events
SELECT 'ODI' kind,COUNT(*) mentions,COUNT(DISTINCT event_id) events FROM fact_complaints
UNION ALL SELECT 'Campaign',COUNT(*),COUNT(DISTINCT event_id) FROM fact_recalls;
