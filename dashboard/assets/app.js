'use strict';
const $=id=>document.getElementById(id),D=window.EV,M=D.months,A='#007F7B',B='#00BEB8',C='#263238',G='#a1deda',W='#E8A23A';
const titles=['维修经营概览','配件与维保成本','车辆及设备行为','纯电投诉与召回'],names=['经营概览','成本分析','服务行为','产品问题'];
const subs=['Service performance','Parts & maintenance cost','Vehicle service behavior','Product & safety signals'];
const fmt=(x,n=0)=>Number.isFinite(x)?x.toLocaleString('en-US',{minimumFractionDigits:n,maximumFractionDigits:n}):'—';
const pct=x=>Number.isFinite(x)?fmt(x*100,1)+'%':'—', usd=x=>'$'+fmt(x),sum=(a,k)=>a.reduce((s,x)=>s+(k?x[k]:x),0);
const unique=a=>[...new Set(a)].sort(), options=(id,l,all)=>{$(id).replaceChildren(...(all?[new Option('全部','ALL')]:[]),...l.map(v=>new Option(v,v)))};
const get=k=>$(k).value,match=(id,v)=>get(id)==='ALL'||get(id)===String(v);
let page=0,idx=0,months=[],rows=[],monthly=[],l,r;
const add=(where,s)=>$(where).insertAdjacentHTML('beforeend',s);
function kpi(label,value,hint,ys){
 let spark='';
 if(ys&&ys.length>1){const min=Math.min(...ys),max=Math.max(...ys);spark='<svg class="spark" viewBox="0 0 86 24" preserveAspectRatio="none"><polyline stroke="'+B+'" stroke-width="1.6" fill="none" points="'+ys.map((v,i)=>[i*86/(ys.length-1),22-(v-min)*20/(max-min||1)].join(',')).join(' ')+'"/></svg>'}
 add('kpis','<div class="kpi"><div class="caption">'+label+'</div>'+spark+'<div class="value">'+value+'</div><small>'+hint+'</small></div>')
}
function block(w,t,n,table=false){
 let id='p'+(++idx);add('grid','<article style="--w:'+w+'"><h2>'+t+'<small>'+n+'</small></h2><div class="'+(table?'scroll':'chart')+'" id="'+id+'"></div></article>');return id
}
const ax={gridcolor:'#edf2f4',zeroline:false,automargin:true,nticks:6,fixedrange:true};
function plot(w,title,unit,traces,opt={}){
 const id=block(w,title,unit),legend=traces.length>1;
 const layout={font:{family:'Segoe UI, Microsoft YaHei, sans-serif',size:11,color:'#586975'},margin:{l:8,r:12,b:8,t:legend?34:10},showlegend:legend,legend:{orientation:'h',x:0,y:1.03,yanchor:'bottom',font:{size:11}},hovermode:'closest',bargap:.32,hoverlabel:{bgcolor:'#101820',font:{color:'#fff'}},xaxis:{...ax,showgrid:false},yaxis:{...ax,rangemode:'tozero'},...opt};
 Plotly.newPlot(id,traces,layout,{responsive:true,showTips:false,displayModeBar:false,scrollZoom:false});
}
function table(w,t,n,head,items,search=false){
 let id=block(w,t,search?'<input aria-label="筛选异常汇总" placeholder="月份 / 站点 / 代码">':n,true);
 function fill(q=''){const vals=items.filter(x=>x.join(' ').toLowerCase().includes(q.toLowerCase()));
 $(id).innerHTML='<table><thead><tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+vals.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>'+(!vals.length?'<div class="empty">当前条件下无记录</div>':'')};
 fill();if(search)$(id).previousSibling.querySelector('input').oninput=e=>fill(e.target.value)
}
const series=k=>monthly.map(a=>sum(a,k)),total=k=>sum(rows,k);
function line(name,y,c=A,extra={}){return {type:'scatter',mode:y.length<3?'lines+markers':'lines',x:months,y,name,line:{color:c,width:2.4},hovertemplate:'%{x}　%{y:,.2f}<extra>'+name+'</extra>',...extra}}
function bars(name,y,c=B,x=months){return {name,x,y,type:'bar',marker:{color:c},hovertemplate:'%{x}　%{y:,}<extra>'+name+'</extra>'}}
function rank(w,title,n,pairs){
 let p=pairs.slice().sort((a,b)=>b[1]-a[1]).slice(0,7).reverse();
 plot(w,title,n,[{type:'bar',orientation:'h',y:p.map(v=>v[0]),x:p.map(v=>v[1]),text:p.map(v=>fmt(v[1])),textposition:'outside',cliponaxis:false,marker:{color:p.map((v,i)=>i===p.length-1?A:'#77cfc9')},hovertemplate:'%{y}　%{x:,}<extra></extra>'}],{yaxis:{...ax,type:'category',showgrid:false,nticks:10},xaxis:{...ax,showticklabels:false,showgrid:false,range:[0,Math.max(...p.map(v=>v[1]),1)*1.28]}})
}
const by=(a,f,k)=>unique(a.map(x=>x[f])).map(v=>[v,sum(a.filter(x=>x[f]===v),k)]);
const t2={overlaying:'y',side:'right',showgrid:false,zeroline:false,automargin:true,rangemode:'tozero',fixedrange:true,nticks:5};
function flagged(size){
 let x=D.tail.filter(v=>months.includes(v.mo)&&match('site',v.site));
 table(size,'超长工单汇总 · 站点 P99','',['月份','站点','代码','张数','均值 / 天'],x.map(v=>[v.mo,v.site,v.reason,v.flagged,fmt(v.mean_days,1)]),true)
}
function mesa(){
 let v=total('total_issue_value'),q=total('total_issue_quantity'),n=total('orders'),u=D.freq[[get('site'),l,r].join('-')],units=sum(u),orders=series('orders'),money=series('total_issue_value');
 if(page===0){
 kpi('关闭维修单 · 张',fmt(n),'不含计划保养',orders);
 kpi('配件出库 · 万美元',fmt(v/1e4,2),'独立库存口径',money);
 kpi('车辆及设备 · 个',fmt(units),'按设备编号去重');
 kpi('平均历时 · 天',fmt(total('minutes')/total('timed')/1440,2),'含等待及零时长记录');
 kpi('超长工单 · 张',fmt(total('long_flag')),'各站点全期第 99 百分位以上',series('long_flag'));
 plot(8,'月度工单与配件出库','按开单月 / 出库月',[bars('维修工单 · 张',orders,G),line('出库 · 万美元',money.map(v=>v/1e4),A,{yaxis:'y2'})],{yaxis2:t2,hovermode:'x unified'});
 const sites=by(rows,'site','orders');
 plot(4,'站点维修量','张',[{...bars('工单',sites.map(v=>v[1]),[A,B],sites.map(v=>v[0]==='EM'?'EM  东区':'FS  西区')),text:sites.map(v=>fmt(v[1])),textposition:'outside',cliponaxis:false}],{bargap:.58,yaxis:{...ax,range:[0,Math.max(...sites.map(v=>v[1]))*1.2]}});
 let counts={};rows.forEach(v=>Object.entries(v.reasons).forEach(([k,m])=>counts[k]=(counts[k]||0)+m));
 rank(4,'维修原因代码','原表代码 · 张',Object.entries(counts));
 plot(4,'开单至结束历时','自然日',[line('平均历时',monthly.map(a=>sum(a,'minutes')/sum(a,'timed')/1440),A,{fill:'tozeroy',fillcolor:'#e1f6f4'})]);
 flagged(4)
 }else if(page===1){
 let delta=r>l?money.at(-1)/money.at(-2)-1:NaN;
 kpi('配件出库 · 美元',usd(v),'不含工单人工支出',money);
 kpi('常备件 · 美元',usd(total('stock_issue_value')),'按站点汇总');
 kpi('专项订购件 · 美元',usd(total('special_order_issue_value')),'占出库额 '+pct(total('special_order_issue_value')/v));
 kpi('每件均值 · 美元',fmt(v/q,2),fmt(q)+' 件，受品类组合影响');
 kpi('选区末月环比',pct(delta),r>l?M[r]+' 对比上月':'需至少两个月');
 plot(7,'月度配件出库构成','美元',[bars('常备件',series('stock_issue_value'),A),bars('专项件',series('special_order_issue_value'),G),line('总额',money,C)],{barmode:'stack',hovermode:'x unified'});
 let first=money[0],last=money.at(-1),qty=series('total_issue_quantity'),volume=(qty.at(-1)-qty[0])*first/qty[0];
 if(months.length>1)plot(5,'首末月金额变动','美元 · 先数量后均值',[{type:'waterfall',x:[M[l],'数量影响','均值与结构',M[r]],measure:['absolute','relative','relative','total'],y:[first,volume,last-first-volume,0],increasing:{marker:{color:B}},decreasing:{marker:{color:W}},totals:{marker:{color:A}},textposition:'outside',text:[first,volume,last-first-volume,last].map(v=>fmt(v)),texttemplate:'%{text}',cliponaxis:false}],{xaxis:{...ax,type:'category',showgrid:false},yaxis:{...ax,range:[0,Math.max(first,first+volume,last)*1.22]}});
 else rank(5,'单月出库','美元',by(rows,'site','total_issue_value'));
 rank(4,'站点出库金额','美元',by(rows,'site','total_issue_value'));
 table(4,'高出库月份核查','★ 超站点均值 2σ',['月份','站点','美元','标准分'],rows.slice().sort((a,b)=>b.score-a.score).map(v=>[v.mo,v.site,usd(v.total_issue_value),v.score>2?'<span class="warn">★ '+fmt(v.score,2)+'</span>':fmt(v.score,2)]));
 table(4,'独立基准 · 2020 公交','固定样本 · 人工 $50/h',['车队','配件 $','人工 $','$/英里'],D.bus.map(v=>[v.fleet==='CNG'?v.depot+' CNG':v.fleet,fmt(v.parts_usd),fmt(v.labor_usd),fmt(v.per_mile,3)]));
 }else{
 kpi('服务车辆及设备',fmt(units),'选区内去重');
 kpi('重复服务设备',fmt(units-u[0]),'所选期内至少两单');
 kpi('重复服务占比',pct(1-u[0]/units),'设备口径');
 kpi('相邻开单 · 天',fmt(total('gap_days')/total('intervals'),2),'上单可早于选区');
 kpi('30 天内再开单',pct(total('hit30')/total('eligible30')),'分母 '+fmt(total('eligible30'))+' 张');
 plot(7,'首次观察与后续开单','张 · 从 2022 年起观察',[bars('首次观察',series('first_seen'),A),bars('后续',monthly.map(a=>sum(a,'orders')-sum(a,'first_seen')),G)],{barmode:'stack'});
 plot(5,'设备服务频次','横轴为单数 · 纵轴为设备数',[bars('设备',u,A,['1','2–5','6–20','21–50','51+'])],{xaxis:{...ax,type:'category'}});
 plot(4,'相邻开单日期间隔','张 · 同日含重叠',[bars('间隔',Array.from({length:6},(_,i)=>sum(rows.map(x=>x.hist[i]))),B,['同日','1–7天','8–30','31–60','61–90','90+'])]);
 table(4,'观察窗口','含同日 · 全站追踪',['天数','可观察','再开单','比例'],[30,60,90].map(h=>[h,fmt(total('eligible'+h)),fmt(total('hit'+h)),pct(total('hit'+h)/total('eligible'+h))]));
 let yr=unique(months.map(m=>m.slice(0,4))),co=D.cohorts[get('site')],vals=['2022','2023','2024','2025'];
 plot(4,'首见年 × 活跃年','设备数 · 整年参考',[{type:'heatmap',x:yr,y:vals,z:vals.map(v=>yr.map(y=>co.find(c=>c[0]==v&&c[1]==y)?.[2]??null)),texttemplate:'%{z}',colorscale:[[0,'#eef8f8'],[1,A]],showscale:false,hoverongaps:false}],{xaxis:{...ax,type:'category'},yaxis:{...ax,type:'category',autorange:'reversed'}});
 }
}
const cn={'FORWARD COLLISION AVOIDANCE':'前向碰撞预防','ELECTRICAL SYSTEM':'电气系统','VEHICLE SPEED CONTROL':'车速控制','UNKNOWN OR OTHER':'其他或未知','SERVICE BRAKES':'行车制动','STEERING':'转向','POWER TRAIN':'动力传动','LANE DEPARTURE':'车道偏离','FUEL/PROPULSION SYSTEM':'燃料与推进','BACK OVER PREVENTION':'倒车防撞','VISIBILITY/WIPER':'视野与雨刮','AIR BAGS':'安全气囊','ENGINE':'发动机','STRUCTURE':'车身结构','SEAT BELTS':'安全带','EXTERIOR LIGHTING':'外部照明','WHEELS':'车轮','EQUIPMENT':'设备','SUSPENSION':'悬架'};
const zh=s=>cn[s]||s;
function product(){
 let fits=x=>match('make',x.make)&&match('model',x.model)&&match('my',x.model_year), date=x=>months.includes(x.mo),
 models=D.models.filter(fits).map(v=>String(v.model_key)),p=D.pc.filter(v=>date(v)&&fits(v)),s=D.ps.filter(v=>date(v)&&fits(v)),
 c=D.rc.filter(v=>date(v)&&v.model_key.split(',').some(k=>models.includes(k)));
 const trend=a=>months.map(m=>sum(a.filter(x=>x.mo===m),'n')),cat=by(s,'system','n').sort((a,b)=>b[1]-a[1]),ms=by(p,'model','n').sort((a,b)=>b[1]-a[1]);
 kpi('独立投诉 · 件',fmt(sum(p,'n')),'按 ODI 编号去重',trend(p));
 kpi('召回活动 · 项',fmt(sum(c,'n')),'同一活动跨车型去重',trend(c));
 kpi('涉及投诉车型 · 款',fmt(ms.length),'选定纯电车型');
 kpi('涉及系统 · 类',fmt(cat.length),'单件投诉可涉及多个系统');
 plot(8,'按接收月追踪 · NHTSA','投诉件数 / 召回活动数',[bars('投诉 · 件',trend(p),B),line('召回 · 项',trend(c),C,{yaxis:'y2'})],{yaxis2:t2,hovermode:'x unified'});
 if(!p.length){add('grid','<article style="--w:4"><div class="empty">当前条件下无投诉记录</div></article>');return}
 rank(4,'车型投诉量','件 · 缺少保有量分母',ms);
 rank(4,'系统分布','系统内去重 · 件',cat.map(v=>[zh(v[0]),v[1]]));
 let hot=cat.slice(0,5),labels=hot.map(v=>zh(v[0]));
 plot(4,'车型与系统','投诉件数',[{type:'heatmap',y:ms.map(v=>v[0]),x:labels,z:ms.map(m=>hot.map(k=>sum(s.filter(v=>v.model===m[0]&&v.system===k[0]),'n'))),colorscale:[[0,'#eef8f8'],[1,A]],texttemplate:'%{z}',showscale:false,xgap:2,ygap:2}],{xaxis:{...ax,tickangle:-28,tickfont:{size:10}},yaxis:{...ax,autorange:'reversed',tickfont:{size:10}}});
 let denom=sum(s,'n'),acc=0;
 plot(4,'系统集中度','前 8 类 · 投诉与系统组合',[bars('件数',cat.slice(0,8).map(v=>v[1]),G,cat.slice(0,8).map(v=>zh(v[0]))),line('累计占比',cat.slice(0,8).map(v=>(acc+=v[1])/denom),A,{x:cat.slice(0,8).map(v=>zh(v[0])),yaxis:'y2',hovertemplate:'%{x}　%{y:.1%}<extra></extra>'})],{yaxis2:{...t2,tickformat:'.0%',range:[0,1]},xaxis:{...ax,tickangle:-36,tickfont:{size:10}}});
}
function render(){
 document.querySelectorAll('#grid .chart').forEach(v=>Plotly.purge(v));
 $('grid').replaceChildren();$('kpis').replaceChildren();idx=0;
 l=M.indexOf(get('start'));r=M.indexOf(get('end'));months=M.slice(l,r+1);
 rows=D.monthly.filter(v=>months.includes(v.mo)&&match('site',v.site));monthly=months.map(m=>rows.filter(v=>v.mo===m));
 $('title').textContent=titles[page];$('scope').textContent='0'+(page+1)+'   /   '+subs[page]+'   ·   '+(page===3?'NHTSA   /   BEV':'Mesa   /   混合车队');
 $('siteWrap').style.display=page===3?'none':'block';document.querySelectorAll('.prod').forEach(x=>x.style.display=page===3?'block':'none');
 [...$('nav').children].forEach((b,i)=>b.classList.toggle('active',page===i));
 $('stamp').textContent=M[l]+' — '+M[r]+'    /    更新 '+D.updated;
 $('note').textContent=['Mesa Fleet Services · 配件出库额覆盖库存业务，无法分摊至单笔维修。超长单仅供核查。','Mesa Fleet Parts Inventory · 变动按件数与每件均值分解。NREL 2020 公交维保含计划保养，独立展示。','Mesa · 再开单排除随访不足样本，可能含并行工单。不能推断故障复修或车主返店。','NHTSA · 2022–2025 车型年，按接收日统计。报告量受暴露规模影响，不能衡量车型故障率。'][page];
 page===3?product():mesa();
}
function models(){options('model',unique(D.models.filter(v=>match('make',v.make)).map(v=>v.model)),true)}
function reset(){options('start',M);options('end',M);$('end').value=M.at(-1);$('site').value='ALL';options('make',unique(D.models.map(v=>v.make)),true);models();options('my',unique(D.models.map(v=>v.model_year)),true);render()}
names.forEach((n,i)=>{add('nav','<button><span>0'+(i+1)+'</span>'+n+'</button>');$('nav').lastChild.onclick=()=>{page=i;render()}});
$('filters').onchange=e=>{if(e.target.id==='make')models();if(get('start')>get('end'))$(e.target.id==='end'?'start':'end').value=e.target.value;render()};
$('reset').onclick=reset;reset();
