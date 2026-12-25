from load import *
d=load(); K=['product_id','branch_id']
s=pd.read_csv('data/processed/sales_fact.csv',parse_dates=['order_date']); s=s[s.order_status!='Cancelled'].copy()
pf=pd.read_csv('data/processed/purchase_fact.csv',parse_dates=['order_date','received_date','expected_delivery_date'])
P=d['products'].set_index('product_id'); im=d['inventory_master']; led=d['stock_ledger']
END=s.order_date.max()
def out(week,name,df): df.to_csv(f'week-{week:02d}/{name}.csv',index=False)
def report(week,title,*parts): open(f'week-{week:02d}/report.md','w').write(f'# Week {week}: {title}\n\n'+'\n'.join(parts))
