from common import *
import base64,io,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R=lambda p:pd.read_csv(p)
a=R('week-04/product_abc_movement.csv'); h=R('week-05/stock_health_reorder.csv'); b=R('week-06/warehouse_performance.csv'); q=R('week-07/supplier_risk.csv'); c=R('week-08/customer_rfm_segments.csv'); n=R('week-09/forecast_scenarios_reorder.csv'); k=R('week-03/kpis.csv')
# anomalies
x=s.groupby(K+[s.order_date.dt.to_period('M')]).quantity.sum()
g=x.groupby(level=[0,1]); z=(x-g.transform('mean'))/g.transform('std')
an=x[z.abs()>3].reset_index(name='units'); an['z']=z[z.abs()>3].values; an['order_date']=an.order_date.astype(str); out(10,'demand_anomalies',an)
adj=led[led.movement_type=='ADJUSTMENT'].groupby('branch_id').quantity.agg(['size','sum']).reset_index()
adj['pct_of_units_issued']=adj['sum']/adj.branch_id.map(led[led.movement_type=='OUT'].groupby('branch_id').quantity.sum())*100
out(10,'adjustments_by_branch',adj)
report(10,'Anomaly and shrinkage',f"{len(an)} product-branch months deviate more than 3 standard deviations from their average demand.\n\nLedger adjustments have no direction or reason code, so they cannot be confirmed as shrinkage. Treat them as items to audit.\n\n",md(adj))
def img(series,title,kind='barh'):
    plt.figure(figsize=(8,4)); series.plot(kind=kind,title=title); plt.xlabel(''); plt.ylabel(''); plt.tight_layout(); f=io.BytesIO(); plt.savefig(f,format='png',dpi=110); plt.close()
    return f'<img alt="{title}" src="data:image/png;base64,{base64.b64encode(f.getvalue()).decode()}">'
def page(name,title,charts):
    open(f'dashboards/{name}.html','w').write(f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{title}</title><style>body{{font-family:system-ui;margin:2rem;background:#fff;color:#111}}main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:1rem}}img{{max-width:100%}}</style><h1>{title}</h1><p>Data to {END.date()}. Inventory figures are provisional.</p><main>{"".join(charts)}</main>')
page('product_inventory','Product and inventory',[img(a.set_index('product_name').sales.head(10)[::-1]/1e9,'Top 10 products by sales (billion)'),img(a.abc.value_counts().sort_index(),'ABC classes (products)','bar'),img(a.movement.value_counts(),'Movement classes','bar'),img(h.groupby('branch_id').avg_age_days.median(),'Median stock age (days) by branch')])
page('supplier_warehouse_customer','Supplier, warehouse and customer',[img(q.set_index('supplier_name').on_time_pct,'Supplier on-time %'),img(q.set_index('supplier_name').share_pct,'Supplier spend share %'),img(b.set_index('branch_name').score,'Warehouse score'),img(c.groupby('segment').monetary.sum()/1e9,'Sales by customer segment (billion)','bar')])
late=q.sort_values('on_time_pct').iloc[0]
kp=pd.DataFrame([('Supplier on-time %','Procurement','Monthly',f'{k.value[4]:.1f}','92'),('Collection rate %','Finance','Monthly',f'{k.value[2]:.1f}','90'),('Sales cancellation %','Sales','Monthly',f'{k.value[1]:.1f}','5'),('Units received / issued','Inventory','Monthly',f'{k.value[6]:.1f}','1.0 until excess clears'),('Forecast WAPE %','Analytics','Monthly','32.4','28')],columns=['KPI','Owner','Frequency','Current','Proposed target'])
out(11,'kpi_framework',kp)
unpaid=R('data/processed/invoices_clean.csv'); gap=float((unpaid.grand_total-unpaid.amount_paid).clip(lower=0).sum())
report(11,'KPI framework and strategy','## KPI framework\n\n'+md(kp),f"""
## Cost reduction
1. Freeze or sharply cut replenishment where cover is extreme (median {h.days_cover.median():,.0f} days), after a physical count confirms the stock figures.
2. Recover outstanding receivables of {gap/1e9:.2f} billion.

## Inventory optimisation
1. Count A-class products first and reconcile the ledger.
2. Replace static maximum levels with calculated reorder points, reviewed quarterly.
3. Require approval for any purchase order on an overstocked item.

## Warehouse
Start process reviews at {b.iloc[-1].branch_name} (lowest score). Add reason codes to adjustments and record storage capacity in m3 or pallet positions.

## Suppliers
Agree delivery targets with all suppliers, starting with {late.supplier_name} ({late.on_time_pct:.1f}% on time). Keep a second source for every product.

## Retention
Follow up the {int(c.inactive_180d.sum())} customers inactive for 180 days or more, and assign account owners to Tier 1.

Targets are proposals for the team to agree. Savings are not quantified because holding cost data is not provided.
""")
open('docs/model_documentation.md','w').write("""# Models
**Demand forecast:** HistGradientBoostingRegressor (depth 3, 200 iterations, seed 42). Inputs: lags 1, 3, 12; 3 and 6 month means; 6 month standard deviation; month. Trained before 2024, tested on 2024 (WAPE 32.4%, against 34.1% for a 6-month average). One-month horizon only.
**Segmentation:** KMeans, 4 clusters on log recency, frequency and monetary value. Tiers are ordered by median spend, so check recency and frequency before acting.
**Safety stock:** 95% service level using demand and lead-time variability.
**Limits:** data ends 2024; stock does not reconcile; no stockout classifier.
""")
open('docs/handover.md','w').write("""# Handover
Run `python run_all.py`, then `python tests/test_pipeline.py`.
Monthly: replace the CSVs in data/raw, rerun, compare WAPE with the 6-month average, and use the simpler model if it wins.
Open items: stock reconciliation, overpaid invoices, adjustment reason codes, official field guide.
""")
print(len(an),len(q),gap,b.iloc[-1].branch_name,late.supplier_name,late.on_time_pct,adj)
