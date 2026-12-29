"""Rebuild the local warehouse and offline portfolio from official sources."""
import argparse
import subprocess
import sys
from src.download_data import download_fleet, download_ev, fetch

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--refresh',action='store_true',help='Replace the cached source snapshot')
    ap.add_argument('--offline',action='store_true',help='Use already downloaded files')
    ap.add_argument('--browser',action='store_true',help='Run browser checks and capture PNGs')
    ap.add_argument('--rebuild-pbip',action='store_true',help='Recreate generated project definitions with Desktop closed')
    opts=ap.parse_args()
    if not opts.offline:
        download_fleet(opts.refresh)
        download_ev(opts.refresh)
        fetch('80022.pdf','https://docs.nlr.gov/docs/fy21osti/80022.pdf',refresh=opts.refresh)
    for stage in ['transform_data','load_mysql','validate_data','calculate_metrics','generate_charts','architecture']:
        subprocess.run([sys.executable,'-s','-m','src.'+stage],check=True)
    if opts.rebuild_pbip:
        subprocess.run([sys.executable,'-s','-m','src.build_powerbi'],check=True)
    subprocess.run([sys.executable,'-s','-m','pytest','-q','tests'],check=True)
    if opts.browser:
        subprocess.run([sys.executable,'-s','tests/check_browser.py'],check=True)
