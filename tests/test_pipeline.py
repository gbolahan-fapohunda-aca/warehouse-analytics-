import pandas as pd, numpy as np
s=pd.read_csv('data/processed/sales_fact.csv'); raw=pd.read_csv('data/raw/sales_orders_lines.csv')
assert len(s)==len(raw), 'sales rows changed'
a=pd.read_csv('week-04/product_abc_movement.csv'); assert np.isclose(a.cum_share.max(),100)
n=pd.read_csv('week-09/forecast_scenarios_reorder.csv')
assert len(n)==180 and n.forecast_units.notna().all() and (n.forecast_units>=0).all()
assert (n.suggested_order>=0).all()
q=pd.read_csv('week-07/supplier_risk.csv'); assert np.isclose(q.share_pct.sum(),100)
print('All tests passed')
