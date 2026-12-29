-- Q22 | Complaint volume by model, no exposure denominator
SELECT make,model,COUNT(DISTINCT event_id) reports FROM fact_complaints JOIN dim_model USING(model_key) GROUP BY make,model ORDER BY reports DESC;
-- Q23 | Count each complaint once per `system`, then compute cumulative share
WITH x AS (SELECT `system`,COUNT(DISTINCT event_id) n FROM fact_complaints JOIN dim_component USING(component_key) GROUP BY `system`)
SELECT `system`,n,SUM(n) OVER(ORDER BY n DESC,`system` ROWS UNBOUNDED PRECEDING)/SUM(n) OVER() cumulative FROM x ORDER BY n DESC,`system`;
-- Q24 | Top 10 detailed complaint categories
SELECT component,COUNT(DISTINCT event_id) reports FROM fact_complaints JOIN dim_component USING(component_key)
GROUP BY component ORDER BY reports DESC,component LIMIT 10;
-- Q25 | Distinct campaigns with multiple model years
SELECT model,COUNT(DISTINCT event_id) campaigns,MIN(day) first_received,MAX(day) latest FROM fact_recalls JOIN dim_model USING(model_key) GROUP BY model ORDER BY campaigns DESC;
-- Q26 | Calendar trend with independent event counts
WITH c AS (SELECT mo,COUNT(DISTINCT event_id) reports FROM dim_date LEFT JOIN fact_complaints USING(day) GROUP BY mo),
r AS (SELECT mo,COUNT(DISTINCT event_id) recalls FROM dim_date LEFT JOIN fact_recalls USING(day) GROUP BY mo)
SELECT * FROM c JOIN r USING(mo) ORDER BY mo;
-- Q27 | Most frequent systems within model-year
WITH x AS (SELECT model,model_year,`system`,COUNT(DISTINCT event_id) n FROM fact_complaints JOIN dim_model USING(model_key)
JOIN dim_component USING(component_key) GROUP BY model,model_year,`system`),
z AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY model,model_year ORDER BY n DESC,`system`) rn FROM x)
SELECT * FROM z WHERE rn<=3 ORDER BY model,model_year,rn;
-- Q28 | Electrical-`system` complaints by model and receipt year
SELECT model,YEAR(day) yr,COUNT(DISTINCT event_id) reports FROM fact_complaints JOIN dim_component USING(component_key)
JOIN dim_model USING(model_key) WHERE `system`='ELECTRICAL SYSTEM' GROUP BY model,YEAR(day) ORDER BY model,yr;
