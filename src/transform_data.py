"""Build conformed date / site dimensions and separate fleet and safety stars."""
import json
from pathlib import Path
import pandas as pd
from src import clean_data as c


def build():
    c.audit.clear()
    c.profile.clear()
    a,b=c.mesa()
    p,r=c.safety(),c.safety(True)
    n=c.buses()
    dates=pd.DataFrame({'day':pd.date_range('2022-01-01','2025-12-31')})
    dates['yr']=dates.day.dt.year
    dates['mo']=dates.day.dt.strftime('%Y-%m')
    both=pd.concat([p,r])
    dims={}
    for key,cols in [('model_key',['make','model','model_year']),('component_key',['component','system'])]:
        t=both[cols].drop_duplicates().sort_values(cols).reset_index(drop=True)
        t[key]=t.index+1
        dims['dim_'+key.split('_')[0]]=t
        for df in (p,r):
            matches=df.merge(t,on=cols,how='left',validate='many_to_one',indicator=True)
            assert matches['_merge'].eq('both').all()
            df[key]=matches[key].values
    fields=['event_id','day','model_key','component_key']
    tables={'dim_date':dates,'dim_site':pd.DataFrame({'site':['FS','EM'],'label':['West Fleet','East Mesa']}),
            'dim_unit':a[['unit_key']].drop_duplicates(),**dims,'fact_service_orders':a,
            'fact_issues':b,'fact_complaints':p[fields],'fact_recalls':r[fields],'fact_bus_cost':n}
    for key,df in tables.items():
        df.to_csv(c.OUT/(key+'.csv'),index=False,date_format='%Y-%m-%d' if key!='fact_service_orders' else None)
    pd.DataFrame(c.profile).to_csv('reports/field_profile.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(c.audit).to_csv('reports/quality.csv',index=False)
    pd.DataFrame([dict(file=f.stem,**json.loads(f.read_bytes())) for f in sorted(c.RAW.glob('*.meta'))
                  if not f.name.startswith(('complaints_', 'recalls_'))]).to_csv('data/manifest.csv',index=False)
    return tables


def read():
    return {f.stem:pd.read_csv(f,parse_dates=['day'] if f.stem in
            ['dim_date','fact_service_orders','fact_issues','fact_complaints','fact_recalls'] else False)
            for f in c.OUT.glob('*.csv')}


if __name__=='__main__':
    print({k:len(v) for k,v in build().items()})
