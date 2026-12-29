-- Q16 | Repeated equipment numbers in the observed window
SELECT COUNT(*) units,SUM(n=1) one_time,SUM(n>1) repeat_units,AVG(n>1) repeat_share
FROM (SELECT unit_key,COUNT(*) n FROM fact_service_orders GROUP BY unit_key) u;
-- Q17 | Independent sequence reconstruction. Same-day gaps are zero
WITH seq AS (SELECT day,LAG(day) OVER w prev,LEAD(day) OVER w nxt FROM fact_service_orders
WINDOW w AS (PARTITION BY unit_key ORDER BY start_at,order_key))
SELECT COUNT(prev) intervals,AVG(DATEDIFF(day,prev)) mean_gap,SUM(nxt=day) same_day FROM seq;
-- Q18 | Next order in 0..N days. Remove right-censored index orders independently
WITH limits AS (SELECT 30 h UNION ALL SELECT 60 UNION ALL SELECT 90)
SELECT h,COUNT(*) eligible, SUM(IF(next_days<=h,1,0)) hits,AVG(IF(next_days<=h,1,0)) next_rate
FROM fact_service_orders CROSS JOIN limits WHERE day<=DATE_SUB('2025-12-31',INTERVAL h DAY) GROUP BY h ORDER BY h;
-- Q19 | Unit frequency distribution
WITH f AS (SELECT unit_key,COUNT(*) n FROM fact_service_orders GROUP BY unit_key)
SELECT CASE WHEN n=1 THEN '01' WHEN n<6 THEN '02-05' WHEN n<=20 THEN '06-20' WHEN n<=50 THEN '21-50' ELSE '51+' END band,
 COUNT(*) units,SUM(n) orders FROM f GROUP BY band ORDER BY band;
-- Q20 | First observed vs subsequent orders
WITH t AS (SELECT day,ROW_NUMBER() OVER(PARTITION BY unit_key ORDER BY start_at,order_key) seq FROM fact_service_orders)
SELECT DATE_FORMAT(day,'%Y-%m') mo,SUM(seq=1) first_seen,SUM(seq>1) subsequent FROM t GROUP BY mo ORDER BY mo;
-- Q21 | Annual activity by first observed cohort
WITH t AS (SELECT unit_key,YEAR(day) yr,MIN(YEAR(day)) OVER(PARTITION BY unit_key) cohort FROM fact_service_orders)
SELECT cohort,yr,COUNT(DISTINCT unit_key) units FROM t GROUP BY cohort,yr ORDER BY cohort,yr;
