-- Q09 | Monthly issued value and growth over 48 complete months
WITH m AS (SELECT mo,SUM(total_issue_value) v,SUM(total_issue_quantity) q,SUM(stock_issue_value) stock,SUM(special_order_issue_value) special
FROM fact_issues INNER JOIN dim_date USING(day) GROUP BY mo HAVING COUNT(*)=2),
w AS (SELECT *,LAG(v) OVER(ORDER BY mo) pv,LAG(v,12) OVER(ORDER BY mo) py FROM m)
SELECT mo,v,q,stock,special,v/NULLIF(pv,0)-1 mom,v/NULLIF(py,0)-1 yoy FROM w ORDER BY mo;
-- Q10 | Annual bridge inputs
SELECT YEAR(day) yr,SUM(total_issue_value) usd,SUM(stock_issue_value) stock,SUM(special_order_issue_value) special,
 SUM(total_issue_quantity) qty,SUM(total_issue_value)/NULLIF(SUM(total_issue_quantity),0) unit_mix
FROM fact_issues GROUP BY YEAR(day) ORDER BY yr;
-- Q11 | Issued value effect of volume then blended unit value (includes mix)
WITH m AS (SELECT day,SUM(total_issue_value) v,SUM(total_issue_quantity) q FROM fact_issues GROUP BY day),
p AS (SELECT *,LAG(q) OVER(ORDER BY day) q0,LAG(v) OVER(ORDER BY day) v0 FROM m)
SELECT day,v-v0 change_usd,(q-q0)*v0/NULLIF(q0,0) volume_effect,v-q*v0/NULLIF(q0,0) mix_effect
FROM p WHERE q0>0 AND q>0 ORDER BY day;
-- Q12 | Flag shops with high special-order exposure
SELECT site,SUM(total_issue_value) usd,SUM(special_order_issue_value)/NULLIF(SUM(total_issue_value),0) special_share,
 SUM(part_delay_hours) delay_hours FROM fact_issues GROUP BY site ORDER BY usd DESC;
-- Q13 | Independent 2020 benchmark by depot and powertrain
SELECT depot,fleet,miles,parts_usd,labor_usd,standard_usd,parts_usd/NULLIF(standard_usd,0) parts_share,
 labor_usd/NULLIF(standard_usd,0) labor_share,standard_usd/NULLIF(miles,0) usd_per_mile,
 RANK() OVER(PARTITION BY depot ORDER BY standard_usd/NULLIF(miles,0) DESC) intensity_rank FROM fact_bus_cost;
-- Q14 | Mileage-weighted battery bus cost, standardized labor only
SELECT SUM(parts_usd) parts,SUM(labor_usd) labor,SUM(standard_usd) standardized,SUM(miles) miles,
 SUM(standard_usd)/NULLIF(SUM(miles),0) usd_mile FROM fact_bus_cost WHERE fleet LIKE 'BEB%';
-- Q15 | Running annual issue value
SELECT site,day,total_issue_value,SUM(total_issue_value) OVER(PARTITION BY site,YEAR(day) ORDER BY day) ytd FROM fact_issues ORDER BY site,day;
