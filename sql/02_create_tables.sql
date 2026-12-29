-- Calendar, service dimensions, and independent product dimensions
CREATE TABLE IF NOT EXISTS dim_date(day DATE PRIMARY KEY,yr SMALLINT NOT NULL,mo CHAR(7) NOT NULL,INDEX(mo));
CREATE TABLE IF NOT EXISTS dim_site(site CHAR(2) PRIMARY KEY,label VARCHAR(40) NOT NULL);
CREATE TABLE IF NOT EXISTS dim_unit(unit_key INT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS dim_model(model_key INT PRIMARY KEY,make VARCHAR(50),model VARCHAR(80),model_year SMALLINT,UNIQUE(make,model,model_year));
CREATE TABLE IF NOT EXISTS dim_component(component_key INT PRIMARY KEY,component VARCHAR(256),`system` VARCHAR(100),INDEX(`system`));
-- One closed corrective order. Minutes are elapsed, including waits.
CREATE TABLE IF NOT EXISTS fact_service_orders(
 order_key INT PRIMARY KEY, unit_key INT NOT NULL, day DATE NOT NULL, site CHAR(2) NOT NULL,
 reason VARCHAR(10), start_at DATETIME, end_at DATETIME, minutes DECIMAL(14,3), has_delay TINYINT,
 gap_days INT, next_days INT, long_flag TINYINT, INDEX(unit_key,start_at),INDEX(site,day),
 FOREIGN KEY(unit_key) REFERENCES dim_unit(unit_key), FOREIGN KEY(day) REFERENCES dim_date(day),
 FOREIGN KEY(site) REFERENCES dim_site(site),CHECK(minutes IS NULL OR minutes>=0));
-- Issued inventory dollars. Never allocate to orders.
CREATE TABLE IF NOT EXISTS fact_issues(
 day DATE NOT NULL,site CHAR(2) NOT NULL, stock_issue_value DECIMAL(15,2),special_order_issue_value DECIMAL(15,2),
 total_issue_value DECIMAL(15,2),total_issue_quantity INT,part_delay_count INT,part_delay_hours DECIMAL(14,2),
 delta DECIMAL(15,2),flag TINYINT, PRIMARY KEY(day,site),
 FOREIGN KEY(day) REFERENCES dim_date(day),FOREIGN KEY(site) REFERENCES dim_site(site));
-- 2020 NREL depot x fleet benchmark, independent of the Mesa calendar
CREATE TABLE IF NOT EXISTS fact_bus_cost(
 depot VARCHAR(30), fleet VARCHAR(30), report_page INT, miles INT, parts_usd DECIMAL(14,2),
 labor_hours DECIMAL(12,2),labor_usd DECIMAL(14,2),standard_usd DECIMAL(14,2),
 per_bus DECIMAL(12,2),per_mile DECIMAL(10,3),PRIMARY KEY(depot,fleet));
-- ODI or campaign x model-year x detailed component. Count distinct events.
CREATE TABLE IF NOT EXISTS fact_complaints(
 event_id VARCHAR(24), day DATE NOT NULL, model_key INT NOT NULL,component_key INT NOT NULL,
 PRIMARY KEY(event_id,model_key,component_key),INDEX(day,model_key),
 FOREIGN KEY(model_key) REFERENCES dim_model(model_key),FOREIGN KEY(day) REFERENCES dim_date(day),
 FOREIGN KEY(component_key) REFERENCES dim_component(component_key));
CREATE TABLE IF NOT EXISTS fact_recalls(
 event_id VARCHAR(24), day DATE NOT NULL, model_key INT NOT NULL,component_key INT NOT NULL,
 PRIMARY KEY(event_id,model_key,component_key),INDEX(day,model_key),
 FOREIGN KEY(model_key) REFERENCES dim_model(model_key),FOREIGN KEY(day) REFERENCES dim_date(day),
 FOREIGN KEY(component_key) REFERENCES dim_component(component_key));
