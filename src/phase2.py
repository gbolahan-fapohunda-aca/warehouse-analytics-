from common import *
# W4
a=s.groupby(['product_id','product_name','category']).agg(sales=('line_total','sum'),units=('quantity','sum')).reset_index()
a['margin']=a.sales-a.units*a.product_id.map(P.unit_cost); a=a.sort_values('sales',ascending=False)
a['cum_share']=a.sales.cumsum()/a.sales.sum()*100
a['abc']=np.where(a.cum_share-a.sales/a.sales.sum()*100<80,'A',np.where(a.cum_share-a.sales/a.sales.sum()*100<95,'B','C'))
recent=s[s.order_date>END-pd.Timedelta(days=365)].groupby('product_id').quantity.sum().reindex(a.product_id).fillna(0)
last=s.groupby('product_id').order_date.max()
a['units_12m']=recent.values; a['days_since_sale']=(END-a.product_id.map(last)).dt.days
rk=a.units_12m.rank(pct=True)
a['movement']=np.select([a.days_since_sale>180,rk>2/3,rk<=1/3],['Dead','Fast','Slow'],'Medium')
yr=s.groupby(['category',s.order_date.dt.year]).quantity.sum().unstack()
yr.columns=[str(c) for c in yr.columns]; yr['change_2024_pct']=(yr['2024']/yr['2023']-1)*100
out(4,'product_abc_movement',a); out(4,'category_demand_trend',yr.reset_index())
report(4,'Product performance and demand',f"A-class products: {(a.abc=='A').sum()} of {len(a)}.\n",md(a[['product_name','sales','units_12m','abc','movement']].head(10)),'\nMovement classes: '+str(a.movement.value_counts().to_dict())+'\n\n## Units by category\n\n'+md(yr,True))
# W5
days=365
dem=s[s.order_date>END-pd.Timedelta(days=days)].groupby(K).quantity.sum()/days
h=im.set_index(K)[['current_stock','max_stock','reorder_level','safety_stock']].copy()
h['daily_demand']=dem.reindex(h.index).fillna(0)
h['days_cover']=h.current_stock/h.daily_demand.replace(0,np.nan)
h['turnover_12m']=h.daily_demand*365/h.current_stock
h['status']=np.select([h.current_stock<=h.safety_stock,h.current_stock<=h.reorder_level,h.current_stock>h.max_stock],['Critical','Reorder','Overstock'],'Healthy')
# FIFO age: stock is made of the newest receipts
age={}
for key,g in led[led.movement_type=='IN'].sort_values('movement_date',ascending=False).groupby(K,sort=False):
    q=g.quantity.values; take=np.clip(h.current_stock[key]-(q.cumsum()-q),0,q)
    age[key]=(take*(END-g.movement_date).dt.days.clip(lower=0).values).sum()/take.sum()
h['avg_age_days']=pd.Series(age)
lt=pf[pf.po_status=='Received']; lt=lt.assign(l=(lt.received_date-lt.order_date).dt.days).groupby(K).l.agg(['mean','std']).reindex(h.index)
md_=s.groupby(K+['order_date']).quantity.sum()
full=pd.date_range(END-pd.Timedelta(days=364),END)
sd=md_.reset_index().query('order_date>=@full[0]').pivot_table(index=K,columns='order_date',values='quantity',aggfunc='sum').reindex(index=h.index,columns=full).fillna(0).std(axis=1)
h['lead_time_days']=lt['mean']
h['calc_safety_stock']=np.ceil(1.65*np.sqrt(lt['mean']*sd**2+h.daily_demand**2*lt['std']**2))
h['calc_reorder_point']=np.ceil(h.daily_demand*lt['mean']+h.calc_safety_stock)
h=h.reset_index(); out(5,'stock_health_reorder',h)
report(5,'Inventory health',f"Status counts: {h.status.value_counts().to_dict()}\n\nMedian days of cover: {h.days_cover.median():,.0f}. Median FIFO stock age: {h.avg_age_days.median():,.0f} days. Median turnover (12m): {h.turnover_12m.median():.4f}.\n\nSafety stock uses a 95% service level (z=1.65), last 12 months of demand and actual lead times. Median calculated reorder point: {h.calc_reorder_point.median():,.0f} units (current setting {h.reorder_level.median():,.0f}).\n")
# W6
dim=P.dimensions_cm.str.split('x',expand=True).astype(float)
foot=dim[0]*dim[1]/10000
b=d['branches'][['branch_id','branch_name','warehouse_capacity']].copy()
b['capacity_m2']=b.warehouse_capacity.str.extract(r'(\d+)')[0].astype(float)*0.0929
b['stock_units']=b.branch_id.map(h.groupby('branch_id').current_stock.sum())
b['footprint_m2_unstacked']=b.branch_id.map((h.current_stock*h.product_id.map(foot)).groupby(h.branch_id).sum())
b['footprint_to_floor_pct']=b.footprint_m2_unstacked/b.capacity_m2*100
months=led.movement_date.dt.to_period('M').nunique()
t=led[led.movement_type!='ADJUSTMENT'].groupby(['branch_id','movement_type']).quantity.sum().unstack()
b['monthly_throughput']=b.branch_id.map(t.sum(axis=1)/months); b['out_to_in']=b.branch_id.map(t.OUT/t.IN)
r=pf[pf.po_status=='Received'].drop_duplicates('po_id')
b['inbound_late_pct']=b.branch_id.map((r.received_date>r.expected_delivery_date).groupby(r.branch_id).mean()*100)
b['median_days_cover']=b.branch_id.map(h.groupby('branch_id').days_cover.median())
rank=lambda x,hi=True:x.rank(pct=True,ascending=hi)
b['score']=(35*rank(b.out_to_in)+25*rank(b.monthly_throughput)+25*rank(b.inbound_late_pct,False)+15*rank(b.footprint_to_floor_pct,False)).round(1)
b=b.sort_values('score',ascending=False); out(6,'warehouse_performance',b)
report(6,'Warehouse operations',"Footprint assumes no stacking or racking, so it is a relative indicator, not true utilisation. Score weights: out/in 35, throughput 25, on-time inbound 25, space 15.\n",md(b[['branch_name','footprint_to_floor_pct','monthly_throughput','inbound_late_pct','score']]))
print(a.movement.value_counts(),a.abc.value_counts(),yr,h.status.value_counts(),h[['days_cover','avg_age_days','calc_reorder_point']].median(),b[['branch_name','footprint_to_floor_pct','inbound_late_pct','score']])
