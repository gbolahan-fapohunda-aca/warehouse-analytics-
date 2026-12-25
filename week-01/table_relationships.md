# Table relationship map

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
