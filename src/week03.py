from load import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=load()
s=pd.read_csv('data/processed/sales_fact.csv',parse_dates=['order_date'])
pf=pd.read_csv('data/processed/purchase_fact.csv')
s=s[s.order_status!='Cancelled'].copy(); pf=pf[pf.po_status!='Cancelled']
s['cogs']=s.quantity*s.standard_cost; s['year']=s.order_date.dt.year
y=s.groupby('year').agg(sales=('line_total','sum'),orders=('so_id','nunique'),units=('quantity','sum'),cogs=('cogs','sum'))
y['gross_margin_pct']=(1-y.cogs/y.sales)*100; y['avg_order_value']=y.sales/y.orders; y['growth_pct']=y.sales.pct_change()*100
y=y.fillna(0)
inv=pd.read_csv('data/processed/invoices_clean.csv')
collect=np.minimum(inv.amount_paid,inv.grand_total).sum()/inv.grand_total.sum()*100
so=d['sales_orders_header']; po=d['purchase_orders_header']; r=po[po.po_status=='Received']
led=d['stock_ledger']; k=['product_id','branch_id']
led=led.sort_values(['movement_date','movement_id'])
me=led.groupby(k+[led.movement_date.dt.to_period('M')]).running_balance.last().unstack(k).ffill()
cost=d['products'].set_index('product_id').unit_cost
value=(me*cost.reindex(me.columns.get_level_values(0)).values).sum(axis=1)
turn=[]
for yr in y.index:
    a=value[value.index.year==yr].mean(); turn.append((int(yr),float(y.cogs[yr]),float(a),float(y.cogs[yr]/a)))
t=pd.DataFrame(turn,columns=['year','cogs','avg_inventory_value','turnover'])
u=led.groupby('movement_type').quantity.sum()
kp=pd.DataFrame([('Sales value, ex tax, non-cancelled',float(s.line_total.sum())),('Sales cancellation rate %',float((so.order_status=='Cancelled').mean()*100)),('Collection rate %',float(collect)),('Purchase value, non-cancelled',float(pf.line_total.sum())),('Supplier on-time delivery %',float((r.received_date<=r.expected_delivery_date).mean()*100)),('PO cancellation rate %',float((po.po_status=='Cancelled').mean()*100)),('Units received / units issued',float(u['IN']/u['OUT']))],columns=['kpi','value'])
kp.to_csv('week-03/kpis.csv',index=False)
open('week-03/kpi_report.md','w').write('# First KPIs\n\n'+md(kp)+'\n## Sales by year\n\n'+md(y,True)+'\n## Inventory turnover (standard cost, month-end balances)\n\n'+md(t)+'\n![Monthly sales](monthly_sales.png)\n')
ms=s.set_index('order_date').line_total.resample('MS').sum()
ax=ms.plot(figsize=(10,4),title='Monthly sales value (ex tax)'); ax.set_xlabel(''); plt.tight_layout(); plt.savefig('week-03/monthly_sales.png',dpi=130)
# features: complete month x product x branch grid, past values only
f=s.assign(month=s.order_date.dt.to_period('M')).groupby(['month']+k).quantity.sum().unstack(k,fill_value=0).stack(k,future_stack=True).fillna(0).rename('units').reset_index().sort_values(k+['month'])
g=f.groupby(k).units
for n in (1,3,12): f[f'lag_{n}']=g.shift(n)
for n in (3,6): f[f'roll_mean_{n}']=g.transform(lambda x:x.shift(1).rolling(n).mean())
f['roll_std_6']=g.transform(lambda x:x.shift(1).rolling(6).std()); f['month_number']=f.month.dt.month
f.to_csv('data/processed/demand_features.csv',index=False)
print(kp.to_string());print(y.to_string());print(t.to_string());print(f.shape)
