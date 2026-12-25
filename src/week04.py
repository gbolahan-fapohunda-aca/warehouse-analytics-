from load import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=load()
s=pd.read_csv('data/processed/sales_fact.csv',parse_dates=['order_date']); s=s[s.order_status!='Cancelled']
p=s.groupby(['product_id','product_name','category']).agg(units=('quantity','sum'),sales=('line_total','sum'),orders=('so_id','nunique'),cost=('standard_cost','mean')).reset_index()
p['gross_margin']=p.sales-p.units*p.cost; p['margin_pct']=p.gross_margin/p.sales*100
p=p.sort_values('sales',ascending=False); before=p.sales.cumsum().shift(fill_value=0)/p.sales.sum()
p['cum_share_pct']=p.sales.cumsum()/p.sales.sum()*100
p['abc']=np.select([before<.8,before<.95],['A','B'],'C')
p.to_csv('week-04/product_performance_abc.csv',index=False)
end=d['stock_ledger'].movement_date.max(); im=d['inventory_master']
recent=s[s.order_date>end-pd.DateOffset(months=12)].groupby(['product_id','branch_id']).quantity.sum()
last=s.groupby(['product_id','branch_id']).order_date.max()
m=im.set_index(['product_id','branch_id'])[['current_stock']].copy()
m['units_12m']=recent.reindex(m.index).fillna(0); m['days_since_sale']=(end-last.reindex(m.index)).dt.days
m['days_of_cover']=m.current_stock/(m.units_12m/365).replace(0,np.nan)
r=m.units_12m.rank(pct=True)
m['movement_class']=np.select([m.days_since_sale.isna()|(m.days_since_sale>180),r>2/3,r>1/3],['Dead','Fast','Medium'],'Slow')
m.to_csv('week-04/movement_classes.csv')
q=s.set_index('order_date').groupby('product_id').quantity.resample('MS').sum().unstack(0).fillna(0)
tr=pd.DataFrame({'last_12m':q.iloc[-12:].sum(),'prior_12m':q.iloc[-24:-12].sum()})
tr['change_pct']=(tr.last_12m/tr.prior_12m-1)*100
season=q.sum(axis=1).groupby(q.index.month).mean(); season=season/season.mean()
tr.sort_values('change_pct').to_csv('week-04/demand_trend.csv')
ax=q.sum(axis=1).rolling(3).mean().plot(figsize=(10,4),title='Units sold, 3-month rolling mean'); ax.set_xlabel(''); plt.tight_layout(); plt.savefig('week-04/demand_trend.png',dpi=130)
open('week-04/report.md','w').write('# Week 4: products, movement and demand\n\n## Top 10 products\n\n'+md(p.head(10)[['product_name','units','sales','margin_pct','abc']])+'\n## ABC summary\n\n'+md(p.groupby('abc').agg(products=('product_id','count'),sales=('sales','sum')),True)+'\n## Movement classes (product-branch)\n\nDead = no sale for 180 days; otherwise thirds by units sold in the last 12 months. Slow is therefore relative.\n\n'+md(m.movement_class.value_counts().rename('records').to_frame(),True)+'\n## Seasonality index by month\n\n'+md(season.rename('index').to_frame(),True)+'\n![Demand](demand_trend.png)\n')
print(p.head(5)[['product_name','sales','abc']].to_string(),p.abc.value_counts(),m.movement_class.value_counts(),tr.change_pct.describe(),season,m.days_of_cover.describe())
