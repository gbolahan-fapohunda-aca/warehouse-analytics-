from load import *
import os; os.makedirs("data/processed",exist_ok=True)
d=load()
for x in d.values():
    for c in x.select_dtypes(include=['object','str']): x[c]=x[c].str.strip()
d['branches']['warehouse_capacity_sqft']=d['branches'].warehouse_capacity.str.extract(r'(\d+)')[0].astype(int)
inv=d['invoices']; paid=d['payments'].groupby('invoice_id').payment_amount.sum()
inv['amount_paid']=inv.invoice_id.map(paid).fillna(0)
inv['overpaid_flag']=inv.amount_paid>inv.grand_total+1
for t,x in d.items(): x.to_csv(f'data/processed/{t}_clean.csv',index=False)
val=[]
def merge(kind,h,l,key,total):
    f=d[l].merge(d[h].drop(columns=['total_gst_amount','grand_total',total]),on=key,validate='m:1').merge(d['products'][['product_id','product_name','category','unit_cost']].rename(columns={'unit_cost':'standard_cost'}),on='product_id',validate='m:1')
    val.append((f'{kind}: rows kept',len(d[l]),len(f)))
    val.append((f'{kind}: line value equals header value',round(float(d[h][total].sum()),2),round(float(f.line_total.sum()),2)))
    f.to_csv(f'data/processed/{kind}_fact.csv',index=False)
merge('sales','sales_orders_header','sales_orders_lines','so_id','total_order_value')
merge('purchase','purchase_orders_header','purchase_orders_lines','po_id','total_cost')
v=pd.DataFrame(val,columns=['check','expected','actual']); v['passed']=np.isclose(v.expected,v.actual)
open('week-02/validation.md','w').write('# Merge validation\n\n'+md(v)); print(v.to_string())
