"""Fetch the official, public inputs. Validate responses before caching."""
import hashlib
import json
from urllib.parse import urlencode, quote
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime, timezone

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

RAW = Path('data/raw')
RAW.mkdir(parents=True, exist_ok=True)
MODELS = [('TESLA','MODEL 3'),('TESLA','MODEL Y'),('HYUNDAI','IONIQ 5'),
          ('KIA','EV6'),('FORD','MUSTANG MACH-E'),('NISSAN','LEAF')]
YEARS = range(2022, 2026)


def fetch(name, url, params=None, *, refresh=False, check=None):
    p = RAW / name
    meta = p.with_suffix(p.suffix + '.meta')
    if p.exists() and meta.exists() and not refresh:
        if hashlib.sha256(p.read_bytes()).hexdigest() == json.loads(meta.read_text())['sha256']:
            return p
    session = requests.Session()
    retry = Retry(total=4, backoff_factor=1.5, status_forcelist=[429, 500, 502, 503, 504])
    session.mount('https://', HTTPAdapter(max_retries=retry))
    r = session.get(url, params=urlencode(params, quote_via=quote) if params else None, timeout=(20, 150))
    r.raise_for_status()
    if check:
        check(r)
    p.write_bytes(r.content)
    meta.write_text(json.dumps(dict(url=r.url, retrieved=datetime.now(timezone.utc).isoformat(),
                                    sha256=hashlib.sha256(r.content).hexdigest(), bytes=len(r.content)),
                              indent=2),encoding='utf8')
    return p


def download_ev(refresh=False):
    # Bulk files avoid model-year lookup aliases and zero-result API responses.
    def one(name):
        folder = "cmpl" if name.startswith(("COMPLAINTS","CMPL")) else "rcl"
        url = f"https://static.nhtsa.gov/odi/ffdd/{folder}/{name}"
        fetch(name,url,refresh=refresh)
        print(name,flush=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, ["CMPL.txt","RCL.txt","FLAT_RCL_POST_2010.zip",
                            "COMPLAINTS_RECEIVED_2020-2024.zip","COMPLAINTS_RECEIVED_2025-2026.zip"]))


def download_fleet(refresh=False):
    for key, name, cols, date in [
        ('dxp5-uzjy','orders', 'work_order_id,work_location_abbreviation,job_type,work_order_status,equipment_number,repair_start_time,repair_end_time,repair_duration_days,is_finished,has_delay,delay_in_hours,reason_for_repair,work_class', 'repair_start_time'),
        ('kcmk-yah6','inventory','inventory_month_date,location_code,stock_issue_value,special_order_issue_value,total_issue_value,total_issue_quantity,part_delay_count,part_delay_hours,total_repairs,id','inventory_month_date')]:
        host = 'https://citydata.mesaaz.gov/'
        fetch(key+'.json',host+'api/views/'+key,refresh=refresh)
        where = f"{date} >= '2022-01-01T00:00:00' AND {date} < '2026-01-01T00:00:00'"
        url = host+'resource/'+key
        count = fetch(name+'_count.json',url+'.json',{'$select':'count(*)','$where':where},refresh=refresh)
        n = int(json.loads(count.read_bytes())[0]['count'])
        for offset in range(0,n,40000):
            p = fetch(f'{name}_{offset}.csv',url+'.csv',{'$select':cols,'$where':where,
                      '$order':date+',:id','$limit':40000,'$offset':offset},refresh=refresh)
            print(p, p.stat().st_size,flush=True)

