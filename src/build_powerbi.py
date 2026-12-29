"""Build a PBIP report and a TMSL semantic model from the exported warehouse."""
import json
import uuid
from pathlib import Path
import pandas as pd
from src.transform_data import read

root=Path('powerbi')
name='EV_Aftersales_Dashboard'
report=root/(name+'.Report')
model=root/(name+'.SemanticModel')
schema='https://developer.microsoft.com/json-schemas/fabric/'
def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def config(url,**kwargs):
    return {'$schema':schema+url+'/schema.json',**kwargs}
def definition(group,v,**kw):
    return config('item/report/definition/'+group+'/'+v,**kw)

theme=dict(name='Current • EV Service',dataColors=['#007F7B','#00BEB8','#263238','#80DAD4','#E8A23A','#D94A4A'],
           background='#FFFFFF',foreground='#101820',tableAccent='#00BEB8',good='#00A67E',bad='#D94A4A',neutral='#E8A23A')
save(root/'theme.json',theme)
save(report/'StaticResources/RegisteredResources/current.json',theme)
save(root/(name+'.pbip'),config('pbip/pbipProperties/1.0.0',version='1.0',artifacts=[{'report':{'path':report.name}}],settings={'enableAutoRecovery':True}))
save(report/'definition.pbir',config('item/report/definitionProperties/2.0.0',version='4.0',datasetReference={'byPath':{'path':'../'+model.name}}))
save(model/'definition.pbism',config('item/semanticModel/definitionProperties/1.0.0',version='1.0',settings={}))
rep=report/'definition'
save(rep/'version.json',definition('versionMetadata','1.0.0',version='2.0.0'))
save(rep/'report.json',definition('report','2.1.0',
    themeCollection={'baseTheme':dict(name='CY24SU10',reportVersionAtImport='5.59',type='SharedResources'),
                     'customTheme':dict(name='current.json',reportVersionAtImport='5.59',type='RegisteredResources')},
    resourcePackages=[dict(name='SharedResources',type='SharedResources',items=[dict(name='CY24SU10',path='BaseThemes/CY24SU10.json',type='BaseTheme')]),
                      dict(name='RegisteredResources',type='RegisteredResources',items=[dict(name='current.json',path='current.json',type='CustomTheme')])]))

integer='#,0'
pct='0.0%;-0.0%;0.0%'
cost='"$"#,0.00'
measures={}
def measure(key,formula,desc,fmt=integer):
    measures[key]=dict(name=key,expression=formula,description=desc,formatString=fmt)
measure('Total Service Orders','DISTINCTCOUNT(fact_service_orders[order_key])','仅纳入已关闭 REPAIR 工单')
measure('Unique Units','DISTINCTCOUNT(fact_service_orders[unit_key])','去重车辆及设备编号，可能含拖车')
measure('Repeat Service Units','COUNTROWS(FILTER(VALUES(fact_service_orders[unit_key]), [Total Service Orders] > 1)) + 0','所选期内至少两张工单的设备数')
measure('Repeat Service Rate','DIVIDE([Repeat Service Units],[Unique Units])','设备重复服务占比，不能解释为车主留存',pct)
measure('Average Repair Duration','AVERAGE(fact_service_orders[minutes])/1440','开单至结束的自然日，包含等待','0.00')
measure('Average Service Interval','AVERAGE(fact_service_orders[gap_days])','相邻开单日期间隔，前单可在所选期之前','0.0')
measure('Long Orders','SUM(fact_service_orders[long_flag])','超过所属站点全期 P99 的工单')
measure('Delay Rate','DIVIDE(SUM(fact_service_orders[has_delay]),[Total Service Orders])','带延迟标记的工单占比',pct)
measure('Issued Value','SUM(fact_issues[total_issue_value])','梅萨配件出库金额，美元，独立于工单',cost)
measure('Stock Value','SUM(fact_issues[stock_issue_value])','常备件出库金额',cost)
measure('Special Value','SUM(fact_issues[special_order_issue_value])','专项订购件出库金额',cost)
measure('Issued Quantity','SUM(fact_issues[total_issue_quantity])','配件出库数量')
measure('Special Share','DIVIDE([Special Value],[Issued Value])','专项订购件出库金额占比',pct)
measure('Previous Month Issued','IF(HASONEVALUE(dim_date[mo]),CALCULATE([Issued Value],DATEADD(dim_date[day],-1,MONTH)))','单月上下文的上月出库额',cost)
measure('Previous Year Issued','IF(HASONEVALUE(dim_date[mo]),CALCULATE([Issued Value],SAMEPERIODLASTYEAR(dim_date[day])))','单月上下文的去年同期出库额',cost)
measure('Monthly Issue Growth','DIVIDE([Issued Value]-[Previous Month Issued],[Previous Month Issued])','出库额环比',pct)
measure('Yearly Issue Growth','DIVIDE([Issued Value]-[Previous Year Issued],[Previous Year Issued])','出库额同比',pct)
measure('Monthly Order Growth','VAR P = IF(HASONEVALUE(dim_date[mo]),CALCULATE([Total Service Orders],DATEADD(dim_date[day],-1,MONTH))) RETURN DIVIDE([Total Service Orders]-P,P)','月度开单量环比',pct)
measure('Order YTD','TOTALYTD([Total Service Orders],dim_date[day])','本年累计维修单')
measure('Issued YTD','TOTALYTD([Issued Value],dim_date[day])','本年累计出库额',cost)
measure('Issue Contribution','DIVIDE([Issued Value],CALCULATE([Issued Value],ALLSELECTED(dim_site)))','所选站点内金额贡献',pct)
measure('Rolling 3M Issued','VAR T = DATESINPERIOD(dim_date[day], MAX(dim_date[day]), -3, MONTH) VAR M = CALCULATE(DISTINCTCOUNT(dim_date[mo]),REMOVEFILTERS(dim_date),T) RETURN IF(M=3 && HASONEVALUE(dim_date[mo]), CALCULATE([Issued Value],REMOVEFILTERS(dim_date),T)/3)','三个完整月出库金额均值',cost)
measure('Total Parts Cost','SUM(fact_bus_cost[parts_usd])','2020 公交配件成本，含维护',cost)
measure('Total Labor Cost','SUM(fact_bus_cost[labor_usd])','公交人工，报告按每小时 50 美元标准化',cost)
measure('Standard Maintenance','SUM(fact_bus_cost[standard_usd])','公交标准化维保费用，含计划保养',cost)
measure('Parts Cost Percentage','DIVIDE([Total Parts Cost],[Standard Maintenance])','同口径公交配件占比',pct)
measure('Labor Cost Percentage','DIVIDE([Total Labor Cost],[Standard Maintenance])','同口径公交人工占比',pct)
measure('USD per Mile','DIVIDE([Standard Maintenance],SUM(fact_bus_cost[miles]))','按里程加权的标准化维保成本','0.000')
measure('Complaints','DISTINCTCOUNT(fact_complaints[event_id])','去重 ODI 编号')
measure('Recall Campaigns','DISTINCTCOUNT(fact_recalls[event_id])','去重召回活动编号')
measure('Reported Models','COUNTROWS(SUMMARIZE(fact_complaints,dim_model[model]))','投诉涉及的车型')
measure('Reported Systems','COUNTROWS(SUMMARIZE(fact_complaints,dim_component[system]))','投诉涉及的系统数')
measure('Model Volume Rank','RANKX(ALLSELECTED(dim_model[model]),[Complaints],,DESC,Dense)','按报告量排序，不能衡量可靠性')
for h in (30,60,90):
    measure(f'Next {h} Days',f'VAR E = FILTER(fact_service_orders, fact_service_orders[day] <= DATE(2025,12,31)-{h}) RETURN DIVIDE(SUMX(E,IF(NOT ISBLANK(fact_service_orders[next_days]) && fact_service_orders[next_days]<={h},1,0)),COUNTROWS(E))',f'窗口充分的开单中 {h} 天内同设备再开单占比，含同日',pct)
(root/'dax_measures.dax').write_text('\n\n'.join('// '+m['description']+'\n'+m['name']+' = '+m['expression'] for m in measures.values()),encoding='utf8')
tables=[]
relationships=[]
data=read()
for key,frame in sorted(data.items()):
    cols=[]
    cast=[]
    for col,s in frame.items():
        dt,mt=('string','type text')
        if col=='day':
            dt,mt='dateTime','type date'
        elif col in ('start_at','end_at'):
            dt,mt='dateTime','type datetime'
        elif col!='event_id' and pd.api.types.is_numeric_dtype(s):
            dt,mt=('int64','Int64.Type') if pd.api.types.is_integer_dtype(s) else ('double','type number')
        cast.append('{"'+col+'", '+mt+'}')
        column=dict(name=col,sourceColumn=col,dataType=dt,summarizeBy='none')
        if col=='day':
            column.update(formatString='yyyy-MM-dd',isKey=key=='dim_date')
        cols.append(column)
    m='let\n    Input = Csv.Document(File.Contents(DataFolder & "/'+key+'.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n    Headers = Table.PromoteHeaders(Input, [PromoteAllScalars=true]),\n    Typed = Table.TransformColumnTypes(Headers, {'+', '.join(cast)+'}, "en-US")\nin\n    Typed'
    (root/'power_query').mkdir(exist_ok=True)
    (root/'power_query'/(key+'.pq')).write_text(m,encoding='utf8')
    t=dict(name=key,columns=cols,partitions=[dict(name=key,mode='import',source=dict(type='m',expression=m.splitlines()))])
    if key=='dim_date':
        t['dataCategory']='Time'
    if key=='fact_service_orders':
        t['measures']=list(measures.values())
    tables.append(t)
for f,k,dim,dk in pd.read_csv('reports/foreign_keys.csv').itertuples(index=False,name=None):
    relationships.append(dict(name=str(uuid.uuid5(uuid.NAMESPACE_DNS,f+k)),fromTable=f,fromColumn=k,toTable=dim,toColumn=dk))
folder='"D:/gpt_space/ev-aftersales-analytics/data/processed" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
(root/'power_query/DataFolder.pq').write_text(folder)
save(model/'model.bim',dict(compatibilityLevel=1600,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',
    tables=tables,relationships=relationships,expressions=[dict(name='DataFolder',kind='m',expression=folder)])))


def lit(v):
    return dict(expr={'Literal':{'Value':v}})


def projection(s):
    if s in measures:
        entity,prop,kind='fact_service_orders',s,'Measure'
    else:
        entity,prop=s.split('.')
        kind='Column'
        assert prop in data[entity]
    return {'field':{kind:{'Expression':{'SourceRef':{'Entity':entity}},'Property':prop}},'queryRef':entity+'.'+prop}


def panel(page,title,kind,xy,**roles):
    global z
    z+=1
    vid=f'{z:020x}'
    x,y,w,h=xy
    settings={'title':[{'properties':dict(show=lit('true'),text=lit("'"+title+"'"),fontSize=lit('13D'),
            fontColor={'solid':{'color':lit("'#263238'")}},alignment=lit("'left'"))}],
            'background':[{'properties':{'show':lit('true'),'transparency':lit('0D'),'color':{'solid':{'color':lit("'#FFFFFF'")}}}}],
            'border':[{'properties':{'show':lit('true'),'radius':lit('9D'),'color':{'solid':{'color':lit("'#E4EAEE'")}}}}]}
    visual=dict(visualType=kind,visualContainerObjects=settings,drillFilterOtherVisuals=True)
    if roles:
        visual['query']={'queryState':{role:{'projections':[projection(i) for i in (seq if isinstance(seq,list) else [seq])]} for role,seq in roles.items()}}
    if kind=='slicer':
        visual['objects']={'data':[{'properties':{'mode':lit("'Dropdown'")}}],
                           'header':[{'properties':{'show':lit('false')}}]}
    if kind=='clusteredBarChart':
        visual['query']['sortDefinition']={'sort':[{'field':projection(roles['Y'])['field'],'direction':'Descending'}]}
    if kind=='card':
        visual['objects']={'categoryLabels':[{'properties':{'show':lit('false')}}],
                           'labels':[{'properties':{'labelDisplayUnits':lit('1D'),'fontSize':lit('25D')}}]}
    save(rep/'pages'/page/'visuals'/vid/'visual.json', definition('visualContainer','2.1.0',name=vid,position=dict(x=x,y=y,z=z,width=w,height=h,tabOrder=z),visual=visual))


pages=[]
z=0
def start(i,title,slicers,cards):
    p='a'+f'{i:019d}'
    pages.append(p)
    save(rep/'pages'/p/'page.json',definition('page','2.0.0',name=p,displayName=title,width=1600,height=900,
         displayOption='FitToPage',objects={'background':[{'properties':dict(color={'solid':{'color':lit("'#F5F7F9'")}},transparency=lit('0D'))}]}))
    panel(p,title+'   ·   EV AFTER-SALES','pageNavigator',(22,14,820,94))
    size=724//len(slicers)
    for j,(label,f) in enumerate(slicers):
        panel(p,label,'slicer',(856+size*j,14,size-10,94),Values=f)
    for j,(label,m) in enumerate(cards):
        panel(p,label,'card',(22+390*j,122,380,115),Values=m)
    return p
def chart(i,title,kind,cat,value):
    panel(p,title,kind,boxes[i],Category=cat,Y=value)
def table(i,title,items):
    panel(p,title,'tableEx',boxes[i],Values=items)
boxes=[(22,252,900,298),(936,252,638,298),(22,565,760,310),(796,565,778,310)]
mesa=[('年份','dim_date.yr'),('站点','dim_site.site')]
months=['dim_date.yr','dim_date.mo']
p=start(1,'01 维修经营概览',mesa,[('关闭维修单 · 张','Total Service Orders'),('服务车辆及设备 · 个','Unique Units'),('平均日历时长 · 天','Average Repair Duration'),('超长工单 · 张','Long Orders')])
chart(0,'开单趋势 · 年 → 月 · 张','lineChart',months,'Total Service Orders')
chart(1,'站点业务量 · 张','clusteredBarChart','dim_site.label','Total Service Orders')
chart(2,'原始原因代码 · 张','clusteredColumnChart','fact_service_orders.reason','Total Service Orders')
table(3,'时间质量与延迟 · Mesa 混合车队',['dim_date.mo','Long Orders','Total Service Orders','Delay Rate','Average Repair Duration'])
p=start(2,'02 配件与成本',mesa,[('出库金额 · USD','Issued Value'),('常备件 · USD','Stock Value'),('专项件 · USD','Special Value'),('专项件金额占比','Special Share')])
chart(0,'出库金额结构 · 年 → 月 · USD','columnChart',months,['Stock Value','Special Value'])
chart(1,'出库金额贡献 · 站点','clusteredBarChart','dim_site.label','Issue Contribution')
table(2,'独立基准 · 2020 公交 · 人工按 $50/h · 不受 Mesa 筛选',['fact_bus_cost.depot','fact_bus_cost.fleet','Total Parts Cost','Total Labor Cost','USD per Mile'])
table(3,'月度出库核查 · USD',['dim_date.mo','Issued Value','Monthly Issue Growth','Yearly Issue Growth','Rolling 3M Issued'])
p=start(3,'03 车辆及设备行为',mesa,[('车辆及设备 · 个','Unique Units'),('多次开单 · 个','Repeat Service Units'),('重复服务占比','Repeat Service Rate'),('相邻开单 · 天','Average Service Interval')])
chart(0,'按开单时间观察 · 同设备再次开单 · 含同日','lineChart',months,['Next 30 Days','Next 60 Days','Next 90 Days'])
chart(1,'各站点重复服务占比','clusteredBarChart','dim_site.label','Repeat Service Rate')
chart(2,'相邻开单日期间隔 · 天','clusteredColumnChart',months,'Average Service Interval')
table(3,'站点月度追踪 · 无车主标识',['dim_date.mo','Unique Units','Repeat Service Units','Repeat Service Rate','Next 30 Days'])
p=start(4,'04 纯电投诉与召回',[('接收年','dim_date.yr'),('品牌','dim_model.make'),('车型','dim_model.model')],
        [('涉及车型 · 款','Reported Models'),('投诉 · 件','Complaints'),('召回 · 项','Recall Campaigns'),('系统分类 · 类','Reported Systems')])
chart(0,'按接收时间 · 独立编号 · 年 → 月','lineChart',months,['Complaints','Recall Campaigns'])
chart(1,'车型投诉量 · 件 · 无保有量分母','clusteredBarChart','dim_model.model','Complaints')
chart(2,'投诉涉及系统 · 多选','clusteredBarChart','dim_component.system','Complaints')
table(3,'产品线索 · 不能推断故障率',['dim_model.model','Complaints','Recall Campaigns','dim_component.component'])
save(rep/'pages/pages.json',definition('pagesMetadata','1.0.0',pageOrder=pages,activePageName=pages[0]))
print('Power BI',len(measures),'measures',z,'visuals')
