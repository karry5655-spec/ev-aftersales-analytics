"""Release only monthly aggregates and distributions, no order or vehicle keys."""
import json
import numpy as np
import pandas as pd
from pathlib import Path
from plotly.offline import get_plotlyjs
from src.transform_data import read


def pack():
    d=read()
    orders=d['fact_service_orders']
    a=orders.copy()
    a['mo']=a.day.dt.strftime('%Y-%m')
    months=sorted(a.mo.unique())
    a['first_seen']=a.gap_days.isna()
    a['same_day']=a.gap_days.eq(0)
    a['zero']=a.minutes.eq(0)
    a['gap_group']=pd.cut(a.gap_days,[-1,0,7,30,60,90,np.inf],labels=False)
    for h in [30,60,90]:
        a['eligible'+str(h)]=a.day<=pd.Timestamp('2025-12-31')-pd.Timedelta(days=h)
        a['hit'+str(h)]=a['eligible'+str(h)]&a.next_days.le(h)
    fields=['minutes','has_delay','long_flag','first_seen','zero','gap_days']+[
        x+str(h) for h in (30,60,90) for x in ('eligible','hit')]
    groups=a.groupby(['mo','site'])
    metrics=groups[fields].sum()
    metrics['orders']=groups.size()
    metrics['timed']=groups.minutes.count()
    metrics['intervals']=groups.gap_days.count()
    metrics['reasons']=[g.reason.value_counts().to_dict() for _,g in groups]
    metrics['hist']=[np.bincount(g.gap_group.dropna().astype(int),minlength=6).tolist() for _,g in groups]
    i=d['fact_issues']
    i['mo']=i.day.dt.strftime('%Y-%m')
    i['score']=i.groupby('site').total_issue_value.transform(lambda s:(s-s.mean())/s.std(ddof=0))
    monthly=metrics.reset_index().merge(i.drop(columns='day'),on=['mo','site'],validate='one_to_one')
    assert len(monthly)==96
    # Exact unit frequency histograms for each possible contiguous month selection.
    freq={}
    for site in ['ALL','EM','FS']:
        x=a if site=='ALL' else a[a.site==site]
        counts=x.pivot_table(index='unit_key',columns='mo',values='order_key',aggfunc='size',fill_value=0)
        mat=counts.reindex(columns=months,fill_value=0).to_numpy()
        sums=np.c_[np.zeros(len(mat),dtype=int),mat.cumsum(axis=1)]
        for l in range(len(months)):
            for r in range(l,len(months)):
                f=sums[:,r+1]-sums[:,l]
                freq[f'{site}-{l}-{r}']=np.histogram(f,[1,2,6,21,51,np.inf])[0].tolist()
    co=a.groupby('unit_key').day.transform('min').dt.year
    act=a.assign(cohort=co,yr=a.day.dt.year)
    cohort={k:g.groupby(['cohort','yr']).unit_key.nunique().reset_index().values.tolist()
            for k,g in [('ALL',act),*list(act.groupby('site'))]}
    def events(t):
        x=d[t].merge(d['dim_model'],validate='many_to_one').merge(d['dim_component'],validate='many_to_one')
        x['mo']=x.day.dt.strftime('%Y-%m')
        return x
    p=events('fact_complaints')
    r=events('fact_recalls')
    assert p.groupby('event_id').model_key.nunique().max()==1
    key=['mo','make','model','model_year']
    pc=p.groupby(key).event_id.nunique().reset_index(name='n')
    ps=p.groupby(key+['system']).event_id.nunique().reset_index(name='n')
    # Bucket campaigns by the exact set of covered models. Recompute union after filtering.
    rc=r.groupby(['mo','event_id']).model_key.apply(lambda s:','.join(map(str,sorted(s.unique()))))
    rc=rc.reset_index().groupby(['mo','model_key']).size().reset_index(name='n')
    def data(df):
        return json.loads(df.to_json(orient='records',force_ascii=False,double_precision=6))
    manifest=pd.read_csv('data/manifest.csv')
    obj=dict(months=months,updated=manifest.retrieved.max()[:10],monthly=data(monthly),freq=freq,
             tail=data(pd.read_csv('reports/sql_results/Q31.csv')),cohorts=cohort,
             pc=data(pc),ps=data(ps),rc=data(rc),models=data(d['dim_model']),bus=data(d['fact_bus_cost']))
    out=Path('dashboard/assets')
    out.mkdir(exist_ok=True,parents=True)
    (out/'data.js').write_text('window.EV='+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+';',encoding='utf8')
    (out/'plotly.min.js').write_text(get_plotlyjs(),encoding='utf8')
    monthly.drop(columns=['reasons','hist']).to_csv('data/sample/monthly.csv',index=False)
    return obj


if __name__=='__main__':
    pack()
