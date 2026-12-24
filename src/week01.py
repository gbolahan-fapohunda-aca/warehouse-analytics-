from load import *
d=load()
desc={'id':'Identifier / join key','date':'Date','qty':'Quantity'}
prof=[]
for t,x in d.items():
    for c in x.columns:
        words=c.replace('_',' ')
        kind='Identifier / join key' if c.endswith('_id') else 'Date' if pd.api.types.is_datetime64_any_dtype(x[c]) else 'Numeric measure' if pd.api.types.is_numeric_dtype(x[c]) else 'Category / text'
        prof.append(dict(table=t,column=c,dtype=str(x[c].dtype),role=kind,description=words.capitalize(),rows=len(x),nulls=int(x[c].isna().sum()),unique=x[c].nunique(),example=x[c].dropna().iloc[0]))
pd.DataFrame(prof).to_csv('week-01/data_dictionary.csv',index=False)
issues=[]
def add(check,count,action): issues.append(dict(check=check,records=int(count),action=action))
so,sl,po,pl,inv,pay,led,im,p=[d[k] for k in ['sales_orders_header','sales_orders_lines','purchase_orders_header','purchase_orders_lines','invoices','payments','stock_ledger','inventory_master','products']]
add('Fully duplicated rows',sum(x.duplicated().sum() for x in d.values()),'None needed')
paid=pay.groupby('invoice_id').payment_amount.sum().reindex(inv.invoice_id).fillna(0).values
add('Invoices paid above total (> 1)',(paid>inv.grand_total+1).sum(),'Flag; confirm with data owner')
add('Product-branch stock above max_stock',(im.current_stock>im.max_stock).sum(),'Flag; review purchasing and max levels')
last=led.sort_values(['movement_date','movement_id']).groupby(['product_id','branch_id']).running_balance.last()
m=im.set_index(['product_id','branch_id'])
add('current_stock differs from last ledger balance',(m.current_stock!=last.reindex(m.index)).sum(),'Check same-day ordering')
q=led.quantity.where(led.movement_type!='OUT',-led.quantity)
calc=m.opening_stock+led.assign(s=q).groupby(['product_id','branch_id']).s.sum().reindex(m.index)
add('current_stock differs from opening + IN - OUT + ADJUSTMENT',(calc!=m.current_stock).sum(),'Confirm sign and treatment of adjustments')
calc2=calc-led[led.movement_type=='ADJUSTMENT'].groupby(['product_id','branch_id']).quantity.sum().reindex(m.index).fillna(0)
add('current_stock differs from opening + IN - OUT (no adjustments)',(calc2!=m.current_stock).sum(),'Compare with check above')
add('Blank received_date',po.received_date.isna().sum(),'Keep blank')
add('Blank received_date on non-cancelled PO',(po.received_date.isna()&(po.po_status!='Cancelled')).sum(),'Investigate if above zero')
pd.DataFrame(issues).to_csv('week-01/issue_log.csv',index=False)
open('week-01/issue_log.md','w').write('# Data quality issue log\n\n'+md(pd.DataFrame(issues)))
open('week-01/table_relationships.md','w').write('''# Table relationship map

```mermaid
erDiagram
 branches ||--o{ customers : branch_id
 branches ||--o{ sales_orders_header : branch_id
 branches ||--o{ purchase_orders_header : branch_id
 customers ||--o{ sales_orders_header : customer_id
 sales_orders_header ||--|{ sales_orders_lines : so_id
 sales_orders_header ||--o| invoices : so_id
 invoices ||--o{ payments : invoice_id
 suppliers ||--o{ purchase_orders_header : supplier_id
 purchase_orders_header ||--|{ purchase_orders_lines : po_id
 products ||--o{ sales_orders_lines : product_id
 products ||--o{ purchase_orders_lines : product_id
 products ||--o{ inventory_master : product_id
 branches ||--o{ inventory_master : branch_id
 products ||--o{ stock_ledger : product_id
 branches ||--o{ stock_ledger : branch_id
```
''')
print(pd.DataFrame(issues).to_string())
