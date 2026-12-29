-- Aggregate the two Mesa facts BEFORE combining shared shop and month
CREATE OR REPLACE VIEW v_mesa_month AS
SELECT m.mo,m.site,m.orders,m.units,m.avg_days,i.total_issue_value FROM
(SELECT mo,site,COUNT(*) orders,COUNT(DISTINCT unit_key) units,AVG(minutes)/1440 avg_days
FROM fact_service_orders JOIN dim_date USING(day) GROUP BY mo,site) m
LEFT JOIN (SELECT mo,site,total_issue_value FROM fact_issues JOIN dim_date USING(day)) i USING(mo,site);
-- Independent compact product series
CREATE OR REPLACE VIEW v_product AS SELECT mo,make,model,`system`,COUNT(DISTINCT event_id) reports
FROM fact_complaints JOIN dim_model USING(model_key) JOIN dim_date USING(day)
JOIN dim_component USING(component_key) GROUP BY mo,make,model,`system`;
-- Local follow-up list. No original order or asset identifiers.
CREATE OR REPLACE VIEW v_review AS SELECT order_key,site,day,reason,minutes/1440 days_elapsed FROM fact_service_orders WHERE long_flag=1;
