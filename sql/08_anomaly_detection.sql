-- Q29 | Screening only: high site-month parts dollars (mean + 2 population SD)
WITH f AS (SELECT site,day,total_issue_value usd,AVG(total_issue_value) OVER w mu,STDDEV_POP(total_issue_value) OVER w sd
FROM fact_issues WINDOW w AS (PARTITION BY site))
SELECT site,day,usd,(usd-mu)/NULLIF(sd,0) z_score FROM f WHERE usd>mu+2*sd ORDER BY usd DESC;
-- Q30 | Shop-specific P99 elapsed time flags, public aggregate
SELECT site,COUNT(*) orders,SUM(long_flag) flagged,MIN(IF(long_flag=1,minutes,NULL))/1440 shortest_flag_days,MAX(minutes)/1440 max_days
FROM fact_service_orders GROUP BY site;
-- Q31 | Long orders by month, shop and source reason
SELECT DATE_FORMAT(day,'%Y-%m') mo,site,reason,COUNT(*) flagged,AVG(minutes)/1440 mean_days
FROM fact_service_orders WHERE long_flag=1 GROUP BY mo,site,reason ORDER BY flagged DESC,mo,site,reason;
-- Q32 | Investigate overlap before treating subsequent orders as repeat failures
WITH f AS (SELECT start_at,LAG(end_at) OVER(PARTITION BY unit_key ORDER BY start_at,order_key) last_close FROM fact_service_orders)
SELECT COUNT(last_close) pairs_checked,SUM(start_at<last_close) overlap_pairs FROM f;
