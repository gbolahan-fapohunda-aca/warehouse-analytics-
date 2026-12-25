from common import *
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import HistGradientBoostingRegressor
# W7
o=d['purchase_orders_header'].copy(); o['late']=(o.received_date-o.expected_delivery_date).dt.days
r=o[o.po_status=='Received']
q=o.groupby('supplier_id').agg(orders=('po_id','size'),cancel_pct=('po_status',lambda x:(x=='Cancelled').mean()*100))
q['spend']=pf[pf.po_status!='Cancelled'].groupby('supplier_id').line_total.sum()
q['share_pct']=q.spend/q.spend.sum()*100
q['on_time_pct']=r.groupby('supplier_id').late.apply(lambda x:(x<=0).mean()*100)
q['avg_days_late']=r.groupby('supplier_id').late.apply(lambda x:x.clip(lower=0).mean())
q['risk_score']=(40*(100-q.on_time_pct).rank(pct=True)+20*q.avg_days_late.rank(pct=True)+15*q.cancel_pct.rank(pct=True)+25*q.share_pct.rank(pct=True)).round(1)
q=q.join(d['suppliers'].set_index('supplier_id').supplier_name).sort_values('risk_score',ascending=False).reset_index()
ps=pf[pf.po_status!='Cancelled'].groupby(['product_id','supplier_id']).line_total.sum()
dep=(ps/ps.groupby(level=0).transform('sum')).groupby(level=0).agg(top_share='max',suppliers='size').reset_index()
hhi=(q.share_pct**2).sum()
out(7,'supplier_risk',q); out(7,'product_dependency',dep)
report(7,'Suppliers',f"Suppliers: {len(q)}. Spend concentration (HHI): {hhi:,.0f}. Top 5 share: {q.share_pct.nlargest(5).sum():.1f}%. Highest single-supplier share for any product: {dep.top_share.max()*100:.1f}%.\n\nRisk score weights: late rate 40, days late 20, cancellations 15, spend share 25.\n\n",md(q[['supplier_name','share_pct','on_time_pct','avg_days_late','risk_score']].head(10)))
# W8
so=s.groupby(['customer_id','so_id','order_date']).agg(value=('line_total','sum'),cost=('standard_cost','size')).reset_index()
s['margin']=s.line_total-s.quantity*s.standard_cost
c=so.groupby('customer_id').agg(recency=('order_date',lambda x:(END-x.max()).days),frequency=('so_id','size'),monetary=('value','sum'),first=('order_date','min'))
c['margin']=s.groupby('customer_id').margin.sum()
for n,col,asc in [('R','recency',False),('F','frequency',True),('M','monetary',True)]: c[n]=pd.qcut(c[col].rank(method='first',ascending=asc),5,labels=False)+1
X=StandardScaler().fit_transform(np.log1p(c[['recency','frequency','monetary']]))
c['cluster']=KMeans(4,n_init=10,random_state=42).fit_predict(X)
prof=c.groupby('cluster')[['recency','frequency','monetary']].median()
order=prof.monetary.sort_values(ascending=False).index
c['segment']=c.cluster.map(dict(zip(order,['Tier 1','Tier 2','Tier 3','Tier 4'])))
c['inactive_180d']=c.recency>180
ret=1-c.inactive_180d.mean(); years=((END-c['first']).dt.days/365).clip(lower=1)
c['clv_3yr']=sum(c.margin/years*ret**t/1.12**t for t in (1,2,3))
yrs=s.groupby(s.order_date.dt.year).customer_id.apply(set)
rt=pd.DataFrame([(y,len(yrs[y]),len(yrs[y]&yrs[y-1])/len(yrs[y-1])*100) for y in yrs.index[1:]],columns=['year','active','retained_pct'])
co=so.assign(cohort=so.customer_id.map(c['first']).dt.year,year=so.order_date.dt.year).groupby(['cohort','year']).customer_id.nunique().unstack()
co.columns=[str(x) for x in co.columns]
out(8,'customer_rfm_segments',c.reset_index()); out(8,'cohorts',co.reset_index()); out(8,'retention',rt)
seg=c.groupby('segment').agg(customers=('monetary','size'),recency=('recency','median'),frequency=('frequency','median'),sales=('monetary','sum'),clv_3yr=('clv_3yr','median')).reset_index()
report(8,'Customers',f"Customers with orders: {len(c)}. Inactive for 180+ days (churn proxy): {c.inactive_180d.mean()*100:.1f}%. Top 20% of customers give {c.monetary.nlargest(int(len(c)*.2)).sum()/c.monetary.sum()*100:.1f}% of sales.\n\nCLV is a simple 3-year margin estimate at a 12% discount rate.\n\n",md(seg),'\n## Year-on-year retention\n\n'+md(rt))
# W9
f=pd.read_csv('data/processed/demand_features.csv'); f['year']=f.month.str[:4].astype(int)
cols=['lag_1','lag_3','lag_12','roll_mean_3','roll_mean_6','roll_std_6','month_number']
tr=f[(f.year<2024)].dropna(); te=f[f.year==2024]
m=HistGradientBoostingRegressor(max_depth=3,learning_rate=.05,max_iter=200,random_state=42).fit(tr[cols],tr.units)
wape=lambda p:float(np.abs(te.units-p).sum()/te.units.sum()*100)
res={'Last month':wape(te.lag_1),'6-month average':wape(te.roll_mean_6),'Gradient boosting':wape(m.predict(te[cols]))}
best=min(res,key=res.get)
# next month forecast
f=f.sort_values(K+['month']); g=f.groupby(K)
nx=g.tail(1)[K].copy(); last=lambda n:g.units.apply(lambda x:x.tail(n).mean()).values
nx['lag_1']=g.units.apply(lambda x:x.iloc[-1]).values; nx['lag_3']=g.units.apply(lambda x:x.iloc[-3]).values; nx['lag_12']=g.units.apply(lambda x:x.iloc[-12]).values
nx['roll_mean_3']=last(3); nx['roll_mean_6']=last(6); nx['roll_std_6']=g.units.apply(lambda x:x.tail(6).std()).values; nx['month_number']=1
nx['forecast_units']={'Last month':nx.lag_1,'6-month average':nx.roll_mean_6,'Gradient boosting':m.predict(nx[cols])}[best]
h=pd.read_csv('week-05/stock_health_reorder.csv')
n=nx[K+['forecast_units']].merge(h[K+['current_stock','calc_reorder_point','lead_time_days','calc_safety_stock']],on=K)
for name,k in [('low',.8),('base',1),('high',1.2),('surge',2)]: n[f'months_cover_{name}']=n.current_stock/(n.forecast_units*k).replace(0,np.nan)
n['stockout_risk']=np.where(n.current_stock<n.forecast_units/30*n.lead_time_days+n.calc_safety_stock,'At risk','Low')
n['suggested_order']=np.where(n.current_stock<n.calc_reorder_point,np.ceil(n.calc_reorder_point+n.forecast_units-n.current_stock),0)
out(9,'forecast_scenarios_reorder',n)
zero=int((led.running_balance<=0).sum())
report(9,'Forecasting and stock risk',"Holdout test on 2024, weighted absolute percentage error (lower is better):\n\n",md(pd.DataFrame(res.items(),columns=['model','WAPE_pct'])),f"\nUsed for forecast (January 2025): {best}.\n\nProduct-branch records at risk: {(n.stockout_risk=='At risk').sum()}. Lowest months of cover, surge case: {n.months_cover_surge.min():,.0f}.\n\nStockout classifier: not trained. The ledger has {zero} rows at or below zero balance, so there are too few stockout events to learn from. Risk is assessed from cover and lead time instead.\n")
import joblib; joblib.dump(m,'models/demand_gbm.joblib')
print(q.head(), hhi, seg, c.inactive_180d.mean(), rt, res, zero,(n.stockout_risk=='At risk').sum(), n.suggested_order.sum(), dep.top_share.max())
