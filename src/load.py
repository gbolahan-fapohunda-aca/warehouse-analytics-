"""Shared loaders. Run scripts from the repository root."""
import pandas as pd, numpy as np
TABLES=['branches','customers','inventory_master','invoices','payments','products','purchase_orders_header','purchase_orders_lines','sales_orders_header','sales_orders_lines','stock_ledger','suppliers']
def load(folder='data/raw'):
    d={}
    for t in TABLES:
        x=pd.read_csv(f'{folder}/{t}.csv')
        for c in x.columns:
            if c.endswith('_date') or c=='customer_since': x[c]=pd.to_datetime(x[c])
        d[t]=x
    return d
def md(df,index=False):
    df=df.reset_index() if index else df
    rows=[[f'{v:,.2f}' if isinstance(v,float) else str(v) for v in r] for r in df.itertuples(index=False)]
    return '\n'.join(['| '+' | '.join(map(str,df.columns))+' |','|'+'---|'*len(df.columns)]+['| '+' | '.join(r)+' |' for r in rows])+'\n'
