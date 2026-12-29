"""Read only the columns used for analysis. Keep source files out of Git."""
import csv
import json
import re
import zipfile
from pathlib import Path

import fitz
import numpy as np
import pandas as pd
from src.download_data import RAW, MODELS

OUT = Path('data/processed')
TMP = Path('data/interim')
for p in (OUT,TMP,Path('reports'),Path('data/sample')):
    p.mkdir(exist_ok=True,parents=True)

audit = []
profile = []


def inspect(name, df):
    for c, s in df.items():
        v = s.value_counts()
        profile.append(dict(source=name, field=c, dtype=str(s.dtype), rows=len(s),
                            distinct=len(v), nulls=int(s.isna().sum()), missing_pct=round(s.isna().mean()*100,4),
                            common=str(v.head(8).to_dict()) if len(v)<150 else None,
                            stats=str(s.describe().to_dict()) if pd.api.types.is_numeric_dtype(s) else None))


def record(name, raw, scoped, clean, duplicates, invalid, amounts=0):
    audit.append(dict(source=name, raw=len(raw), cols=len(raw.columns), in_scope=len(scoped),
                      after=len(clean), duplicates=duplicates, invalid_dates=invalid,
                      amount_flags=amounts, missing_pct=round(raw.isna().mean().mean()*100,4)))


def read_mesa(key):
    n = int(json.loads((RAW/f'{key}_count.json').read_bytes())[0]['count'])
    df = pd.concat([pd.read_csv(RAW/f'{key}_{i}.csv',dtype={'equipment_number':'string'})
                    for i in range(0,n,40000)],ignore_index=True)
    if len(df) != n:
        raise ValueError('Source count mismatch: '+key)
    inspect(key,df)
    return df


def mesa():
    raw = read_mesa('orders')
    x = raw.query("job_type == 'REPAIR' and work_order_status == 'CLOSED' and is_finished == True").copy()
    a = x.drop_duplicates().copy()
    if not a.work_order_id.is_unique or a[['equipment_number','work_order_id']].isna().any().any():
        raise ValueError('Conflicting or missing keys')
    a['start_at'] = pd.to_datetime(a.repair_start_time,errors='coerce')
    a['end_at'] = pd.to_datetime(a.repair_end_time,errors='coerce')
    a['minutes'] = (a.end_at-a.start_at).dt.total_seconds()/60
    bad = a.minutes.isna() | a.minutes.lt(0)
    a.loc[bad].to_csv(TMP/'time_exceptions.csv',index=False)
    a.loc[bad,'minutes'] = np.nan
    a = a[a.start_at.notna()].copy()
    record('Mesa orders',raw,x,a,len(x)-len(x.drop_duplicates()),int(bad.sum()))
    a['day'] = a.start_at.dt.normalize()
    a['reason'] = a.reason_for_repair.fillna('UNK')
    a['site'] = a.work_location_abbreviation
    a['order_key'] = pd.factorize(a.work_order_id,sort=True)[0]+1
    a['unit_key'] = pd.factorize(a.equipment_number,sort=True)[0]+1
    a = a.sort_values(['unit_key','start_at','order_key'])
    a['gap_days'] = a.groupby('unit_key').day.diff().dt.days
    a['next_days'] = -a.groupby('unit_key').day.diff(-1).dt.days
    a['p99_minutes'] = a.groupby('site').minutes.transform(lambda s:s.quantile(.99))
    a['long_flag'] = a.minutes.gt(a.p99_minutes).astype(int)
    a[['order_key','work_order_id','unit_key','equipment_number']].to_csv(TMP/'keys.csv',index=False)
    b = read_mesa('inventory')
    y = b.drop_duplicates().copy()
    y['day'] = pd.to_datetime(y.inventory_month_date,errors='coerce')
    y['site'] = y.location_code
    y['delta'] = y.total_issue_value - y.stock_issue_value - y.special_order_issue_value
    amounts = ['stock_issue_value','special_order_issue_value','total_issue_value']
    y['flag'] = (y.delta.ne(0) | y[amounts].lt(0).any(axis=1) | y[amounts].isna().any(axis=1)).astype(int)
    record('Mesa issues',b,b,y,len(b)-len(y),int(y.day.isna().sum()),int(y.flag.sum()))
    return (a[['order_key','unit_key','day','site','reason','start_at','end_at','minutes',
               'has_delay','gap_days','next_days','long_flag']].assign(has_delay=a.has_delay.astype(int)),
            y[['day','site',*amounts,'total_issue_quantity','part_delay_count','part_delay_hours','delta','flag']])


def safety(recall=False):
    names = ['FLAT_RCL_POST_2010.zip'] if recall else [
        'COMPLAINTS_RECEIVED_2020-2024.zip','COMPLAINTS_RECEIVED_2025-2026.zip']
    idx = [1,2,3,4,6,10,15] if recall else [1,3,4,5,11,16,45]
    pieces=[]
    for name in names:
        with zipfile.ZipFile(RAW/name) as z, z.open(z.namelist()[0]) as f:
            pieces.append(pd.read_csv(f,sep='\t',encoding='latin1',quoting=csv.QUOTE_NONE,
                                      header=None,usecols=idx,dtype='string',keep_default_na=False))
    raw=pd.concat(pieces,ignore_index=True)
    raw.columns=['event_id','make','model','model_year','component']+(['product_type','day'] if recall else ['day','product_type'])
    label = 'NHTSA recall' if recall else 'NHTSA ODI'
    raw = raw.apply(lambda s:s.str.strip()).replace('',pd.NA)
    inspect(label,raw)
    raw['day']=pd.to_datetime(raw.day,format='%Y%m%d',errors='coerce')
    raw['model']=raw.model.replace({'MUSTANG MACH E':'MUSTANG MACH-E'})
    selected = raw[raw.product_type.eq('V') & raw.make.isin([m for m,_ in MODELS]) & raw.model_year.between('2022','2025')]
    selected = selected.merge(pd.DataFrame(MODELS,columns=['make','model']),validate='many_to_one')
    x=selected[selected.day.between('2022-01-01','2025-12-31')].copy()
    x['component']=x.component.fillna('UNSPECIFIED')
    a=x.drop_duplicates().copy()
    a['system']=a.component.str.split(':').str[0].str.strip()
    record(label,raw,x,a,len(x)-len(a),int(selected.day.isna().sum()))
    if a.event_id.isna().any() or a.groupby('event_id').day.nunique().max()>1:
        raise ValueError('Missing or inconsistent event identity')
    return a


def buses():
    # Fixed 2020 columns only. Read dollars directly, without recomputing from rounded hours.
    frames=[]
    with fitz.open(RAW/'80022.pdf') as pdf:
        for page,site,models,slots in [(87,'Pomona',['BEB 35FC','BEB 40FC','CNG'],[1,3,5]),
                                       (94,'Arcadia',['BEB 40E2','CNG'],[0,1])]:
            t=pdf[page-1].get_text().split('Fleet mileage')[-1]
            fields=['miles','parts_usd','labor_hours','labor_usd','standard_usd','per_bus','per_mile']
            vals=[float(v.replace(',','')) for v in re.findall(r'(?m)^\s*([\d,]+(?:\.\d+)?)\s*$',t)]
            matrix=np.array(vals).reshape(7,-1)
            for model,col in zip(models,slots):
                frames.append(dict(depot=site, fleet=model, report_page=page, **dict(zip(fields,matrix[:,col]))))
    df=pd.DataFrame(frames)
    inspect('NREL',df)
    record('NREL 2020',df,df,df,0,0,int((df.parts_usd+df.labor_usd-df.standard_usd).abs().gt(.01).sum()))
    return df

