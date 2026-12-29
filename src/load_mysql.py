"""Run from repository root. An existing foreign schema is never reset."""
import os
from pathlib import Path
import re
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text
from src.transform_data import read

RESULTS=Path('reports/sql_results')
RESULTS.mkdir(parents=True,exist_ok=True)


def connect():
    load_dotenv()
    return create_engine(URL.create('mysql+pymysql',host=os.getenv('MYSQL_HOST','127.0.0.1'),
                port=int(os.getenv('MYSQL_PORT',3306)),username=os.environ['MYSQL_USER'],
                password=os.environ['MYSQL_PASSWORD'],query={'charset':'utf8mb4'}))


def run(tables=None):
    frames=tables or read()
    files=sorted(Path('sql').glob('0*.sql'))
    engine=connect()
    plan=[]
    for f in files:
        for chunk in f.read_text(encoding='utf8').split(';'):
            stmt=re.sub(r'(?m)^--.*$','',chunk).strip()
            if stmt:
                plan.append((f.name[:2],stmt,re.search(r'-- (Q\d+) \| (.+)',chunk)))
    with engine.connect() as db:
        print('MySQL',db.scalar(text('SELECT VERSION()')),flush=True)
        for step,stmt,_ in plan:
            if step=='01':
                db.execute(text(stmt))
        known=set(db.execute(text("SHOW FULL TABLES WHERE Table_type='BASE TABLE'")).scalars())
        if known and known!=set(frames):
            raise ValueError('Schema conflict: choose a dedicated empty ev_aftersales schema.')
        for step,stmt,_ in plan:
            if step=='02':
                db.execute(text(stmt))
        db.commit()
        with db.begin():
            names=sorted(frames)
            for key in reversed(names):
                if not re.fullmatch(r'(dim|fact)_[a-z_]+',key):
                    raise ValueError(key)
                db.execute(text('DELETE FROM '+key))
            for key in names:
                df=frames[key]
                df.to_sql(key,db,schema='ev_aftersales',if_exists='append',index=False,chunksize=1500,method='multi')
                assert db.scalar(text('SELECT COUNT(*) FROM '+key))==len(df)
        index=[]
        for step,stmt,match in plan:
            if step=='09':
                db.execute(text(stmt))
            elif match:
                key,label=match.groups()
                result=pd.read_sql(text(stmt),db)
                result.to_csv(RESULTS/(key+'.csv'),index=False)
                index.append(f'| [{key}]({key}.csv) | {label} | {len(result)} |')
                if key in ('Q04','Q16','Q03'):
                    print(result.to_string(index=False))
        (RESULTS/'README.md').write_text('# MySQL results\n\n| Query | Decision | Rows |\n|---|---|---:|\n'+'\n'.join(index)+'\n',encoding='utf8')
        pd.read_sql(text('SELECT * FROM v_mesa_month ORDER BY mo,site'),db).to_csv('data/sample/mesa_month.csv',index=False)
        pd.read_sql(text("""SELECT TABLE_NAME,COLUMN_NAME,REFERENCED_TABLE_NAME,REFERENCED_COLUMN_NAME
                  FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA='ev_aftersales'
                  AND REFERENCED_TABLE_NAME IS NOT NULL ORDER BY TABLE_NAME,COLUMN_NAME"""),db).to_csv('reports/foreign_keys.csv',index=False)
        db.commit()
    engine.dispose()


if __name__=='__main__':
    run()


