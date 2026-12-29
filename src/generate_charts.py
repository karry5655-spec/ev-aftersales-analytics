"""Presentation charts and schema diagrams. All annotations are calculated."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import seaborn as sns
from src.validate_data import query
from src.transform_data import read

A,B,C,G,W='#007F7B','#00BEB8','#101820','#A7DFDA','#D7831D'
sns.set_theme(style='whitegrid',font='DejaVu Sans',rc={'axes.edgecolor':'#ffffff','grid.color':'#e4eaee','text.color':C})
out=Path('assets/charts')
out.mkdir(exist_ok=True,parents=True)
def panel(i,title,subtitle,y,source='City of Mesa  /  Fleet Services',period='2022 – 2025'):
    global fig,ax
    fig=plt.figure(figsize=(12,6.75))
    ax=fig.add_axes([.105,.19,.835,.52])
    fig.text(.06,.905,f'EV    /    AFTERSALES      +      {i:02d}     •     {period}',color=A,size=10,weight='bold')
    fig.text(.06,.811,title,weight='bold',size=22)
    fig.text(.06,.75,subtitle,color='#526975',size=12)
    fig.text(.06,.055,'SOURCE    /    '+source,color='#687784',size=9)
    fig.text(.94,.055,'YUFAN RUAN     •     RYAN',color=A,size=9,ha='right',weight='bold')
    ax.set_ylabel(y,size=10,labelpad=10)
    ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
    ax.grid(axis='x',visible=False)
    ax.tick_params(labelsize=10)
def save(key):
    fig.savefig(out/(key+'.png'),dpi=190)
    plt.close(fig)
def timeline(values):
    x=np.arange(len(values))
    ax.plot(x,values,color=A,lw=2.6)
    ax.fill_between(x,values,alpha=.11,color=B)
    ax.set_ylim(0,max(values)*1.17)
    ax.set_xticks(x[::6],query(5).mo[::6])
    ax.margins(x=.02)
    j=np.argmax(values)
    ax.scatter(j,values[j],color=W,zorder=5)
    ax.annotate(f'{values[j]:,.0f}',(j,values[j]),xytext=(0,10),textcoords='offset points',ha='center')
def bars(names,vals):
    rect=ax.bar(names,vals,color=[A if i==np.argmax(vals) else G for i in range(len(vals))],width=.63)
    ax.bar_label(rect,labels=[f'{v:,.0f}' for v in vals],padding=5,size=11)
    ax.set_ylim(0,max(vals)*1.18)

def render():
    d=read()
    a=d['fact_service_orders']
    b=query(5)
    panel(1,'Closed repair orders by opening month',f'{b.mo[b.n.idxmax()]} was the busiest month with {b.n.max():,} orders. Preventive maintenance is excluded.','Orders')
    timeline(b.n)
    save('01_monthly_service_trend')
    ev=query(13).query("fleet!='CNG'").sort_values('fleet')
    panel(2,'What goes into bus maintenance cost?',f"Labor at $50/hour accounts for {ev.labor_usd.sum()/ev.standard_usd.sum():.1%} of the three battery-electric fleets’ standardized cost.",'USD','NREL 80022  /  Appendices C.2 and E.2','2020')
    ax.bar(ev.fleet,ev.parts_usd,color=A,label='Parts')
    ax.bar(ev.fleet,ev.labor_usd,color=G,bottom=ev.parts_usd,label='Labor at a common rate')
    ax.legend(frameon=False)
    save('02_bus_maintenance_breakdown')
    panel(3,'Battery bus maintenance cost per mile','Mileage, depot and fleet age differ. Compare operating conditions before attributing a gap to design.','USD per mile','NREL 80022  /  C.2 and E.2','2020')
    x=ev.sort_values('usd_per_mile',ascending=False)
    ax.yaxis.set_major_formatter(StrMethodFormatter('${x:.2f}'))
    rc=ax.bar(x.fleet,x.usd_per_mile,color=[A,B,G],width=.58)
    ax.bar_label(rc,labels=[f'${v:.3f}' for v in x.usd_per_mile],padding=5)
    ax.set_ylim(0,x.usd_per_mile.max()*1.2)
    save('03_bus_fleet_cost_per_mile')
    x,y=query(10).iloc[-2:].itertuples(index=False)
    effect=(y.qty-x.qty)*x.usd/x.qty
    mix=y.usd-x.usd-effect
    panel(4,'Why did parts issue value change?',f'Fewer units contributed ${effect:,.0f}. The change in blended value offset ${mix:,.0f}.','USD change','City of Mesa  /  Fleet Parts Inventory','2025 vs 2024')
    rc=ax.bar(['Quantity effect','Unit value and mix','Net change'],[effect,mix,y.usd-x.usd],color=[C,B,A],width=.55)
    ax.bar_label(rc,labels=[f'{v:,.0f}' for v in [effect,mix,y.usd-x.usd]],padding=5)
    ax.set_ylim(effect*1.2,mix*1.6)
    save('04_issue_value_drivers')
    f=query(19)
    panel(5,'A small group accounts for much of the work',f'The 51+ group accounts for {f.orders.iloc[-1]/len(a):.1%} of orders. Usage and equipment class are unknown.','Equipment numbers')
    bars(['1 order','2–5','6–20','21–50','51+'],f.units)
    save('05_repeat_service')
    gaps=a.gap_days.dropna()
    panel(6,'Time between consecutive openings',f'Median gap is {gaps.median():.0f} days. {gaps.eq(0).sum():,} same-day pairs warrant a parallel-order check.','Intervals')
    bars(['Same day','1–7 d','8–30 d','31–60 d','61–90 d','91+ d'],np.histogram(gaps,[0,1,8,31,61,91,np.inf])[0])
    save('06_service_intervals')
    src='NHTSA ODI  /  Six battery-electric models, model years 2022–2025'
    x=query(22)
    panel(7,'Complaint reports by battery-electric model',f'{x.model.iloc[0]} accounts for {x.reports.iloc[0]/x.reports.sum():.1%} of sample reports. No exposure denominator is available.','Distinct reports',src)
    bars(x.model,x.reports)
    save('07_product_complaints')
    x=query(26)
    panel(8,'When were the complaints received?',f'{x.reports.sum():,} distinct reports. The peak in {x.mo[x.reports.idxmax()]} is a lead for review, not an incident date.','Distinct reports',src)
    timeline(x.reports)
    save('08_complaint_trend')
    x=query(23).head(8)
    panel(9,'Concentration of reported systems',f'The first eight systems cover {x.cumulative.iloc[-1]:.1%} of distinct report–system pairs. One report can cite several systems.','Report–system pairs',src)
    ax.bar(range(8),x.n,color=G)
    ax.set_xticks(range(8),['Forward\ncollision','Electrical','Speed\ncontrol','Other /\nunknown','Service\nbrakes','Steering','Power\ntrain','Lane\ndeparture'])
    t=ax.twinx()
    t.grid(False)
    t.plot(range(8),100*x.cumulative,color=A,lw=2,marker='o')
    t.set_ylim(0,100)
    t.yaxis.set_major_formatter(StrMethodFormatter('{x:.0f}%'))
    save('09_component_pareto')
    x=pd.read_csv('data/sample/monthly.csv')
    panel(10,'Which shop months warrant review?',f'{(x.score>2).sum()} shop-month above its site mean plus two standard deviations. Review stock movements before escalation.','Standard deviations','City of Mesa  /  Fleet Parts Inventory')
    for site,color in [('EM',B),('FS',C)]:
        g=x[x.site==site]
        ax.plot(np.arange(len(g)),g.score,label=site,color=color)
    ax.set_xticks(np.arange(0,48,6),b.mo[::6])
    ax.axhline(2,color=W,ls='--',label='Review line')
    ax.legend(frameon=False,ncol=3,loc='upper left')
    save('10_issue_value_screen')


if __name__=='__main__':
    render()
