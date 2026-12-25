from load import *
d=load(); led=d['stock_ledger']; end=led.movement_date.max(); start=end-pd.DateOffset(months=12)
b=d['branches'].set_index('branch_id'); pr=d['products'].set_index('product_id')
cap=b.warehouse_capacity.str.extract(r'(\d+)')[0].astype(float)
dim=pr.dimensions_cm.str.split('x',expand=True).astype(float)
foot=dim[0]*dim[1]/929.03  # sq ft per unit if not stacked
st=d['inventory_master'].copy(); st['sqft']=st.current_stock*st.product_id.map(foot)
r=pd.DataFrame({'capacity_sqft':cap,'unstacked_footprint_sqft':st.groupby('branch_id').sqft.sum()})
r['stack_levels_needed']=r.unstacked_footprint_sqft/r.capacity_sqft
l=led[(led.movement_date>start)&(led.movement_type!='ADJUSTMENT')]
t=l.groupby(['branch_id',l.movement_date.dt.to_period('M'),'movement_type']).quantity.sum().unstack().fillna(0)
tot=t.sum(axis=1)
r['units_in_12m']=t['IN'].groupby(level=0).sum(); r['units_out_12m']=t['OUT'].groupby(level=0).sum()
r['out_to_in']=r.units_out_12m/r.units_in_12m
r['peak_to_average']=tot.groupby(level=0).max()/tot.groupby(level=0).mean()
po=d['purchase_orders_header']; po=po[(po.po_status=='Received')&(po.received_date>start)&(po.received_date<=end)]
po=po.assign(lt=(po.received_date-po.order_date).dt.days,ok=po.received_date<=po.expected_delivery_date,late=(po.received_date-po.expected_delivery_date).dt.days.clip(lower=0))
g=po.groupby('branch_id')
r['inbound_lead_days']=g.lt.mean(); r['on_time_pct']=g.ok.mean()*100; r['avg_days_late']=g.late.mean()
h=pd.read_csv('week-05/stock_health_reorder.csv')
r['overstock_pct']=h.assign(o=h.status=='Overstock').groupby('branch_id').o.mean()*100
r['excess_value']=h.groupby('branch_id').excess_value.sum()
def n(x,high=True):
    v=(x-x.min())/(x.max()-x.min()) if x.max()>x.min() else x*0+.5
    return v if high else 1-v
r['score']=100*(.30*n(r.out_to_in)+.25*n(r.on_time_pct)+.15*n(r.avg_days_late,False)+.15*n(r.excess_value,False)+.15*n(r.units_out_12m/r.capacity_sqft))
r['rank']=r.score.rank(ascending=False,method='min').astype(int)
r=r.join(b.branch_name).sort_values('rank'); r.to_csv('week-06/warehouse_scorecard.csv')
open('week-06/report.md','w').write('# Week 6: capacity, throughput, scoring\n\n## Capacity (estimate)\n\nFootprint assumes no stacking; racking height and aisle space are not in the data.\n\n'+md(r[['branch_name','capacity_sqft','unstacked_footprint_sqft','stack_levels_needed']])+'\n## Throughput and bottlenecks\n\n'+md(r[['branch_name','units_in_12m','units_out_12m','peak_to_average','on_time_pct','avg_days_late']])+'\n## Score\n\nWeights: out-to-in 30%, on-time 25%, days late 15%, excess value 15%, units out per sq ft 15%. Scores are relative between branches. The weights are a proposal for the team to agree.\n\n'+md(r[['rank','branch_name','score']]))
print(r.set_index('branch_name').round(3).T.to_string())
