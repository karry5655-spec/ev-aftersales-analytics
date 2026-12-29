-- Q04 | Overall throughput and elapsed time
SELECT COUNT(*) orders,COUNT(DISTINCT unit_key) units,AVG(minutes)/1440 AS mean_days,SUM(long_flag) tail FROM fact_service_orders;
-- Q05 | Full calendar months, same-month prior year and rolling volume
WITH m AS (SELECT mo,COUNT(order_key) n FROM dim_date LEFT JOIN fact_service_orders USING(day) GROUP BY mo),
 w AS (SELECT *,LAG(n) OVER(ORDER BY mo) prev,LAG(n,12) OVER(ORDER BY mo) prior_year,
 AVG(n) OVER(ORDER BY mo ROWS 2 PRECEDING) ma,ROW_NUMBER() OVER(ORDER BY mo) rn FROM m)
SELECT mo,n,n/NULLIF(prev,0)-1 mom,n/NULLIF(prior_year,0)-1 yoy,IF(rn>=3,ma,NULL) moving_3m FROM w ORDER BY mo;
-- Q06 | Compare capacity by shop without summing unique units across shops
SELECT site,COUNT(*) orders,COUNT(DISTINCT unit_key) units,AVG(minutes)/1440 mean_days,AVG(has_delay) delay_share FROM fact_service_orders GROUP BY site;
-- Q07 | Annual throughput
SELECT yr,COUNT(*) orders,COUNT(DISTINCT unit_key) units,AVG(minutes)/1440 mean_days FROM fact_service_orders JOIN dim_date USING(day) GROUP BY yr ORDER BY yr;
-- Q08 | Identify reason codes carrying most workload
SELECT reason,COUNT(*) orders,SUM(minutes)/1440 elapsed_days,DENSE_RANK() OVER(ORDER BY COUNT(*) DESC) volume_rank
FROM fact_service_orders GROUP BY reason HAVING COUNT(*)>=20 ORDER BY volume_rank;
