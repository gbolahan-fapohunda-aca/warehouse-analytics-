from load import *
d=load(); led=d['stock_ledger']; im=d['inventory_master']; k=['product_id','branch_id']
end=led.movement_date.max(); start=end-pd.DateOffset(months=12)
s=pd.read_csv('data/processed/sales_fact.csv',parse_dates=['order_date']); s=s[(s.order_status!='Cancelled')&(s.order_date>start)]
cost=d['products'].set_index('product_id').unit_cost
m=im.set_index(k).copy()
l=led.sort_values(['movement_date','movement_id'])
me=l.groupby(k+[l.movement_date.dt.to_period('M')]).running_balance.last().unstack(k).ffill()
m['avg_stock_12m']=me.iloc[-12:].mean().reindex(m.index)
m['units_12m']=s.groupby(k).quantity.sum().reindex(m.index).fillna(0)
m['turnover_12m']=m.units_12m/m.avg_stock_12m
# aging: FIFO, current stock is assumed to be the newest receipts
rec=led[led.movement_type=='IN'].sort_values('movement_date',ascending=False).copy()
rec['before']=rec.groupby(k).quantity.cumsum()-rec.quantity
rec=rec.join(m.current_stock,on=k)
rec['held']=np.minimum(rec.quantity,(rec.current_stock-rec.before).clip(lower=0))
rec['bucket']=pd.cut((end-rec.movement_date).dt.days,[-1,90,180,365,730,99999],labels=['0-90','91-180','181-365','1-2 years','over 2 years'])
rec['value']=rec.held*rec.product_id.map(cost)
age=rec.groupby('bucket',observed=False)[['held','value']].sum(); age['value_share_pct']=age.value/age.value.sum()*100
# safety stock and reorder point: 95% service level, daily demand incl. zero days
days=pd.date_range(start+pd.Timedelta(days=1),end)
dd=s.groupby(['order_date']+k).quantity.sum().unstack(k).reindex(days).fillna(0)
po=d['purchase_orders_header']; po=po[po.po_status=='Received'].copy(); po['lt']=(po.received_date-po.order_date).dt.days
x=d['purchase_orders_lines'].merge(po[['po_id','branch_id','lt']],on='po_id')
g=x.groupby(k).lt
m['lead_mean']=g.mean().reindex(m.index); m['lead_std']=g.std().reindex(m.index)
m['daily_mean']=dd.mean().reindex(m.index).fillna(0); m['daily_std']=dd.std().reindex(m.index).fillna(0)
m['calc_safety_stock']=np.ceil(1.645*np.sqrt(m.lead_mean*m.daily_std**2+m.daily_mean**2*m.lead_std**2))
m['calc_reorder_point']=np.ceil(m.daily_mean*m.lead_mean+m.calc_safety_stock)
m['calc_max']=m.calc_reorder_point+np.ceil(m.daily_mean*30)
m['status']=np.select([m.current_stock<=m.calc_safety_stock,m.current_stock<=m.calc_reorder_point,m.current_stock>m.calc_max],['Critical','Reorder','Overstock'],'Healthy')
m['excess_units']=(m.current_stock-m.calc_max).clip(lower=0); m['excess_value']=m.excess_units*cost.reindex(m.index.get_level_values(0)).values
m.to_csv('week-05/stock_health_reorder.csv'); age.to_csv('week-05/aging.csv')
st=m.status.value_counts().rename('records').to_frame()
open('week-05/report.md','w').write('# Week 5: turnover, aging, stock health\n\nPeriod: 12 months to '+str(end.date())+'. Stock figures are provisional (see the Week 1 issue log).\n\n## Stock status\n\n'+md(st,True)+'\n## Aging (FIFO estimate)\n\n'+md(age,True)+f'\nMedian annual turnover: {m.turnover_12m.median():.4f}\n\nExcess stock value at standard cost: {m.excess_value.sum():,.0f}\n\n## Method\nSafety stock = 1.645 x sqrt(L x sd_d^2 + d^2 x sd_L^2). Reorder point = d x L + safety stock. Target maximum = reorder point + 30 days of demand.\n')
print(st,age,m.turnover_12m.median(),m.excess_value.sum(),(m.current_stock*cost.reindex(m.index.get_level_values(0)).values).sum(),m[['lead_mean','calc_safety_stock','safety_stock','calc_reorder_point','reorder_level']].median())
