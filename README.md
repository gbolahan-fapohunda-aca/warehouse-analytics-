# Heavy Supplier, Inventory & Warehouse Analytics: Phases 1-2 (Weeks 1-6)

## Run
1. Copy the 12 dataset CSVs into `data/raw/`.
2. `pip install -r requirements.txt`
3. From this folder: `python src/week01.py`, then `week02.py` to `week06.py` in order.

`data/processed/` (cleaned tables, sales and purchase fact tables, demand features) is created by the scripts and is not committed.

## Deliverables
- Week 1: data dictionary, issue log, relationship map, load script (`src/load.py`)
- Week 2: cleaned tables and merge validation
- Week 3: KPIs, sales trend chart, demand features

## Findings
- Units received are about 18 times units issued, so stock builds up and inventory turnover falls from 0.13 (2019) to 0.01 (2024). All 180 product-branch records are above max stock. Confirm whether this is a property of the simulated data.
- 312 invoices show payments above the invoice total.
- `current_stock` does not reconcile with opening stock plus ledger movements. Treat stock figures as provisional.
- Sales value fell 3.8% in 2024.

## Notes
- Sales and purchase values exclude tax and cancelled orders. Collection rate caps each invoice at its total.
- Turnover uses current standard cost and month-end ledger balances.
- Data dictionary descriptions are derived from column names; check them against the official field guide.

## Phase 2 (Weeks 4-6)
- Week 4: product performance and ABC, movement classes, demand trend
- Week 5: turnover, FIFO aging, stock status, safety stock and reorder point
- Week 6: capacity estimate, throughput, branch scorecard

Stock-based results are provisional until current_stock is reconciled.

## Weeks 4-12
- `week-04` to `week-11`: a report and result tables for each week
- `dashboards/`: two HTML dashboards (static charts; open in a browser)
- `docs/`: model documentation and handover
- `week-12/final_presentation.pptx` (`node src/deck.js`, needs pptxgenjs)
