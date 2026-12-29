"""Offline reconciliation of extracted MySQL query results against Pandas."""
from pathlib import Path
import json
import hashlib
import pandas as pd
import numpy as np
from src.transform_data import read


def query(n):
    return pd.read_csv(f'reports/sql_results/Q{n:02d}.csv')


def validate():
    d=read()
    a,b=d['fact_service_orders'],d['fact_issues']
    checks=[]
    def check(name,ok):
        if not ok:
            raise AssertionError(name)
        checks.append(name)
    for row in pd.read_csv('data/manifest.csv').itertuples():
        check('SHA-256 '+row.file,hashlib.sha256(Path('data/raw',row.file).read_bytes()).hexdigest()==row.sha256)
    for f,col,dim,key in pd.read_csv('reports/foreign_keys.csv').itertuples(index=False,name=None):
        check(f'{f}.{col} → {dim}.{key}',d[dim][key].is_unique and d[f][col].isin(d[dim][key]).all())
    check('Q04 order grain',a.order_key.is_unique and len(a)==query(4).orders[0])
    check('Q04 time',np.isclose(a.minutes.mean()/1440,query(4).mean_days[0]))
    check('Q16 distinct units',a.unit_key.nunique()==query(16).units[0])
    check('Q16 repeats',(a.unit_key.value_counts()>1).sum()==query(16).repeat_units[0])
    check('96 shop months',not b.duplicated(['day','site']).any() and len(b)==96)
    check('Issue components',(b.total_issue_value==b.stock_issue_value+b.special_order_issue_value).all())
    view=pd.read_csv('data/sample/mesa_month.csv')
    check('Order / inventory reconciliation',len(view)==96 and view.orders.sum()==len(a) and view.total_issue_value.sum()==b.total_issue_value.sum())
    for num,df,col in [(5,a,'n'),(9,b,'v')]:
        s=df.groupby(df.day.dt.to_period('M'))
        s=s.size() if num==5 else s.total_issue_value.sum()
        x=query(num)
        check(f'Q{num} calendar',len(x)==48 and np.array_equal(s.index.astype(str),x.mo))
        check(f'Q{num} totals',np.array_equal(s.values,x[col]))
        for h,k in [(1,'mom'),(12,'yoy')]:
            check(f'Q{num} '+k,np.allclose(s.pct_change(h,fill_method=None),x[k],equal_nan=True,atol=.000051))
        if num==5:
            check('3-month moving average',np.allclose(s.rolling(3).mean(),x.moving_3m,equal_nan=True))
    x=query(11)
    check('Q11 bridge',np.allclose(x.volume_effect+x.mix_effect,x.change_usd,atol=.01))
    e=d['fact_bus_cost'].query('fleet!="CNG"')
    check('Q14 NREL totals',np.isclose(e.parts_usd.sum()+e.labor_usd.sum(),query(14).standardized[0]))
    seq=a.sort_values(['unit_key','start_at','order_key'])
    nxt=(seq.groupby('unit_key').day.shift(-1)-seq.day).dt.days
    check('Q17 intervals',np.isclose(nxt.mean(),query(17).mean_gap[0],atol=.00005))
    for x in query(18).itertuples():
        ok=seq.day<=pd.Timestamp('2025-12-31')-pd.Timedelta(days=x.h)
        check(f'Q18 {x.h} days',ok.sum()==x.eligible and (ok & nxt.le(x.h)).sum()==x.hits)
    for table,i in [('fact_complaints',0),('fact_recalls',1)]:
        check('Q03 '+table,d[table].event_id.nunique()==query(3).events[i])
    check('Q23 final share',np.isclose(query(23).cumulative.iloc[-1],1))
    check('Q30 flags',int(a.long_flag.sum())==query(30).flagged.sum())
    Path('reports/reconciliation.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf8')
    print('Passed',len(checks),'comparisons')
    return checks


if __name__=='__main__':
    validate()
