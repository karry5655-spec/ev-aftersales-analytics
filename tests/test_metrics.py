from pathlib import Path
import json
import pandas as pd
import numpy as np
from src.transform_data import read


def test_public_release():
    obj=json.loads(Path('dashboard/assets/data.js').read_text(encoding='utf8')[10:-1])
    assert 'event_id' not in str(obj) and 'unit_key' not in str(obj) and 'order_key' not in str(obj)
    assert len(obj['freq'])==3*48*49//2
    a=read()['fact_service_orders']
    for site,l,r in [('EM',10,28),('ALL',0,47),('FS',47,47)]:
        x=a[a.day.dt.strftime('%Y-%m').between(obj['months'][l],obj['months'][r])]
        if site!='ALL':
            x=x[x.site==site]
        actual=np.histogram(x.unit_key.value_counts(),[1,2,6,21,51,np.inf])[0].tolist()
        assert actual==obj['freq'][f'{site}-{l}-{r}']


def test_independent_events():
    d=read()
    for table in ['fact_complaints','fact_recalls']:
        assert d[table].event_id.nunique()<len(d[table])
    c=d['fact_complaints'].merge(d['dim_component'],validate='many_to_one')
    assert len(c.drop_duplicates(['system','event_id']))==pd.read_csv('reports/sql_results/Q23.csv').n.sum()


def test_cost_basis():
    b=read()['fact_bus_cost']
    assert np.allclose(b.standard_usd,b.parts_usd+b.labor_usd)
    assert np.allclose(b.standard_usd/b.miles,b.per_mile,atol=.00051)
    assert not {'repair_cost','customer_id'} & set(read()['fact_service_orders'])

