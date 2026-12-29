"""Inspect the exact Git index about to be published. Never print matching content."""
import subprocess
import re
import json
from pathlib import Path
from urllib.parse import unquote
import pandas as pd
import numpy as np

files=subprocess.check_output(['git','ls-files','-z']).decode().strip('\0').split('\0')
banned=re.compile(r'(^|/)(\.pbi|\.local|\.venv|\.env(?!\.example)|data/(?:processed|interim|raw|private)|__pycache__)(/|$)|\.(?:pbix|abf|pem|log|key|zip)$',re.I)
sensitive=[r'(?i)(?:[a-z]:[\\/]+Users[\\/]+|/home/[a-z0-9_\-]+/)',r'gh[pousr]_[A-Za-z0-9_]{30,}',r'github_pat_[A-Za-z0-9_]{20,}',r'-----BEGIN [A-Z ]*PRIVATE KEY',r'(?i)mysql(?:\+pymysql)?://[^/:\s]+:[^@]+@',r'(?<!\.)\b[A-HJ-NPR-Z0-9]{8}[0-9X][A-HJ-NPR-Z0-9]{2}[0-9]{6}\b',r'\b(?:EM|FS)-20\d\d-\d{1,7}\b']
bad=[]
for name in files:
    p=Path(name)
    if banned.search(name):
        bad.append((name,'excluded type'))
    if p.suffix in ('.png','.jpg'):
        continue
    s=p.read_text(encoding='utf-8-sig')
    if name=='dashboard/assets/plotly.min.js':
        from plotly.offline import get_plotlyjs
        assert s.strip()==get_plotlyjs().strip()
        continue
    for k,pat in enumerate(sensitive):
        if re.search(pat,s):
            bad.append((name,k))
    if p.suffix=='.md':
        for target in re.findall(r'\]\(([^)]+)\)',s):
            if target.startswith(('http','mailto:','#')):continue
            f=p.parent/unquote(target.split('#')[0])
            if not f.exists():bad.append((name,'missing link '+target))
    if p.suffix=='.ipynb':
        doc=json.loads(s)
        assert all(c.get('execution_count') is not None for c in doc['cells'] if c['cell_type']=='code')
        assert not any(o['output_type']=='error' for c in doc['cells'] for o in c.get('outputs',[]))
public=Path('dashboard/assets/data.js').read_text(encoding='utf8')
for key in ['vin','summary','unit_key','event_id','order_key','start_at','end_at','equipment_number','work_order_id','email','phone']:
    assert '"'+key+'"' not in public
for n in ['README.md','README_CN.md']:
    assert n in files
for scope in ['all','dec2025']:
    r=pd.read_csv(f'reports/dax_{scope}.csv')
    assert r.shape==(1,36)
    x=r.iloc[0]
    if scope=='all':
        assert x['[Total Service Orders]']==94046 and x['[Complaints]']==4757 and x['[Recall Campaigns]']==60
        assert np.isclose(x['[Next 30 Days]'],71494/92337)
    else:
        assert x['[Issued Value]']==560588 and np.isclose(x['[Monthly Issue Growth]'],560588/427323-1)
        assert np.isclose(x['[Yearly Issue Growth]'],560588/572083-1)
print('Checked',len(files),'files. Flags:',bad)
assert not bad
