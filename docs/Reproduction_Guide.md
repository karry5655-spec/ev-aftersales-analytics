# Run locally · 复现说明

## Quick view

Download the repository as a ZIP and extract it. Open dashboard/index.html with its sibling assets directory intact. No server, Python, password or external CDN is needed. For the editable report follow [Power BI](../powerbi/data_model.md).

## Rebuild the underlying tables

Use Python 3.12, MySQL Community Server 8.0.46 or compatible 8.0, Git and a browser. In PowerShell from the repository root run

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
~~~

Provide MYSQL_HOST, MYSQL_PORT, MYSQL_USER and MYSQL_PASSWORD in the local .env only. Use an account with schema privileges limited to ev_aftersales and a dedicated database. SQL 01 creates that schema. SQL 02 creates ten tables. The pipeline replaces rows of these ten project tables in a single transaction. Never target a shared production schema. The loader rejects a non-matching table inventory. Original workstation users should keep their existing .env. The private MySQL 8 instance uses localhost port 33861 and its startup script is .local/start.ps1, independent of other services. These machine-specific files are deliberately excluded from Git.

~~~powershell
.\.venv\Scripts\python.exe run_pipeline.py
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe tests/check_browser.py
~~~

- Default mode reuses matching SHA-256 cache entries and fetches missing public files. The two dated complaint archives may be renamed when a new calendar year opens. Consult the [official index](https://www.nhtsa.gov/nhtsa-datasets-and-apis) before changing the suffix. Keep the receipt-date filter. A live source is not a frozen mirror.
- Use --offline after download, --refresh to replace source snapshots or --browser to capture Plotly screenshots after tests. The optional --rebuild-pbip rewrites the generated PBIP definitions. Close Desktop and save your manual edits separately first. Opening the checked-in project requires no regeneration.
- Use Jupyter with the same environment to run notebooks in numerical order after the pipeline. The notebooks read processed exports and the source snapshots where appropriate. All five have saved outputs.
- MySQL results are saved in reports/sql_results. Check reports/reconciliation.json and the pytest result. Reopen the PBIP, refresh, then compare [DAX](../reports/dax_all.csv) before making updated claims. Report narratives, desktop screenshots and CV materials describe this release and do not auto-update.
- If only Python inspection is desired after downloads, run python -m src.transform_data. The validation, visualization and SQL notebooks expect the SQL exports. To use an existing MySQL server without automatic installation, only the client dependencies in requirements.txt are needed.

## Publication

Publish only dashboard/ as a static branch, or serve it locally. Before any new release verify the allow-list, all image paths and data terms. Keep .env, .local, .pbi, logs, PBIX, raw, interim and processed files private. Rebuild charts using python -m src.generate_charts.
