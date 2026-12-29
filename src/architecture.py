"""Draw the catalog relationships exported by MySQL and the pipeline."""
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
plt.rcParams['font.family']='DejaVu Sans'
from matplotlib.patches import FancyBboxPatch
import pandas as pd
from pathlib import Path

out=Path('assets/architecture')
out.mkdir(exist_ok=True,parents=True)
dark='#101820'
teal='#007f7b'
def start(heading,sub):
    global f,ax
    f,ax=plt.subplots(figsize=(15,8.4))
    f.subplots_adjust(0,0,1,1)
    ax.set(xlim=(0,15),ylim=(0,8.4))
    ax.axis('off')
    f.patch.set_facecolor('#f5f7f9')
    ax.text(.55,7.65,heading,color=dark,size=23,weight='bold')
    ax.text(.55,7.22,sub,color='#536571',size=12)
def box(x,y,label,sub,fill='white',width=3.9):
    ax.add_patch(FancyBboxPatch((x-width/2,y-.48),width,.96,boxstyle='round,pad=0.05,rounding_size=.12',facecolor=fill,edgecolor='#dfe7eb'))
    ax.text(x-width/2+.15,y+.10,label,fontsize=13,weight='bold',color=dark if fill=='white' else 'white')
    ax.text(x-width/2+.15,y-.24,sub,fontsize=10,color='#526571' if fill=='white' else '#d5f7f5')
def arrow(x,y,x2,y2):
    ax.annotate('',xy=(x2,y2),xytext=(x,y),arrowprops=dict(arrowstyle='-|>',lw=1.6,color='#60a7a4'))
def save(name):
    f.savefig(out/name,dpi=165)
    plt.close(f)
start('Warehouse    /    ev_aftersales','MySQL 8.0   •   Arrows point from primary key to foreign key. Each arrow represents a one-to-many relationship.')
places={'dim_unit':(2.45,6.15),'dim_site':(2.45,4.6),'dim_date':(2.45,3.05),'dim_model':(2.45,1.5),'dim_component':(12.5,2.3),
        'fact_service_orders':(7.45,6.15),'fact_issues':(7.45,4.6),'fact_complaints':(7.45,3.05),'fact_recalls':(7.45,1.5),'fact_bus_cost':(12.5,5.4)}
labels=['unit_key  •  equipment number proxy','site  •  EM and FS','day  •  1,461 dates','model_key  •  make / model / year','component_key  •  detailed category',
        'order_key  •  one corrective order','site + day  •  month end','ODI × model-year × component','Campaign × model-year × component','2020 depot × fleet  •  standalone']
for f1,k,d,dk in pd.read_csv('reports/foreign_keys.csv').itertuples(index=False,name=None):
    x,y=places[d]
    x2,y2=places[f1]
    s=1 if x2>x else -1
    arrow(x+2*s,y+(y2-y)*.09,x2-2.03*s,y2+(y-y2)*.09)
for (label,(x,y)),v in zip(places.items(),labels):
    box(x,y,label,v,('white' if label.startswith('dim') else dark if label=='fact_bus_cost' else teal))
ax.text(.55,.39,'No physical relationship between the Mesa fleet and individual NHTSA reports. NREL has no shared dimensions.',color=teal,size=11)
save('er.png')
start('From public records to operational questions','Four independent evidence streams   /   One controlled publication boundary')
for j,(x,head) in enumerate([(2.5,'01    SOURCE'),(7.5,'02    PANDAS + MYSQL'),(12.5,'03    ANALYSIS')]):
    ax.text(x-1.94,6.62,head,color=teal,weight='bold',size=11)
for i,row in enumerate([
 [('Mesa repairs','CSV  /  shop work orders'),('Separate PM and repair','Sequence by unit and opening'),('Service and intervals','Throughput, time, repeat activity')],
 [('Mesa inventory','CSV  /  shop-month totals'),('Reconcile stock and special','Check two shops × 48 months'),('Issue value bridge','Quantity vs blended unit value')],
 [('NHTSA safety records','ZIP  /  two types of events'),('Count distinct identifiers','ODI reports and campaigns'),('Product signals','System mix, volume, Pareto')],
 [('NREL Foothill Transit','PDF  /  C.2 and E.2, 2020'),('Read benchmark tables','Keep standardized labor separate'),('Maintenance reference','Parts, labor and mileage')]]):
    y=5.82-i*1.28
    for j,(label,desc) in enumerate(row):
        box(2.5+j*5,y,label,desc,[dark,'white',teal][j])
        if j<2:arrow(4.55+j*5,y,5.45+j*5,y)
ax.text(.56,.74,'PRIVATE     /     raw files, crosswalk, database, PBIX',color=dark,size=12,weight='bold')
ax.text(7.2,.74,'PUBLIC     /     PBIP, SQL, charts and aggregate-only Plotly',color=teal,size=12,weight='bold')
save('pipeline.png')

