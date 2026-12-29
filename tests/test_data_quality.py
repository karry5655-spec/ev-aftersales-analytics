import pandas as pd
from src.transform_data import read
from src.validate_data import validate


def test_warehouse():
    assert len(validate())>=30


def test_identity_and_date():
    d=read()
    for k in ('fact_complaints','fact_recalls'):
        assert not d[k].duplicated(['event_id','model_key','component_key']).any()
        assert d[k].day.between('2022-01-01','2025-12-31').all()
    assert len(d['dim_date'])==1461
    assert (d['fact_service_orders'].minutes.dropna()>=0).all()


def test_scope():
    x=pd.read_csv('reports/quality.csv').set_index('source')
    assert x.loc['Mesa orders','after']==len(read()['fact_service_orders'])
    assert (x.after+x.duplicates<=x.in_scope).all()

