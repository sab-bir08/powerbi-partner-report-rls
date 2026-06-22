# Power BI Partner Performance Report — Row-Level Security

A Power BI report giving regional sales managers a self-service view of partner performance — where each manager sees **only their own team's accounts** through DAX row-level security.

> _Synthetic-data demo. The real `.pbix` and its data are confidential. This repo shows the model, the DAX, and a mock of the report built on randomly generated data._

## Report mock-up

![Dashboard mock-up](assets/dashboard_mockup.svg)

## Data model — star schema + RLS

![Data model](assets/data_model.svg)

## Highlights

- **Star schema:** `fact_Earnings` joined to `dim_Partner`, `dim_Date`, `dim_Manager`
- **Row-Level Security:** one role per team, filtered on `dim_Manager[Team]`, written to tolerate formatting variations in the source field
- **Measures:** KPIs plus time-intelligence — MoM %, 3-month average, baseline-vs-recent delta
- **Automated refresh:** scheduled Mon–Fri via Power Automate

## Key DAX

**Row-Level Security** — one role per team, applied as a filter on `dim_Manager`:

```dax
-- Role "North Team"
SEARCH ( "north", LOWER ( TRIM ( dim_Manager[Team] ) ), 1, 0 ) > 0
-- Role "South Team"
SEARCH ( "south", LOWER ( TRIM ( dim_Manager[Team] ) ), 1, 0 ) > 0
-- Dynamic alternative: one role driven by a user -> team mapping
dim_Manager[UserEmail] = USERPRINCIPALNAME ()
```

**Measures & time intelligence:**

```dax
Total Residual  = SUM ( fact_Earnings[Residual] )
Active Partners = DISTINCTCOUNT ( fact_Earnings[MID] )
Residual MoM %  = DIVIDE ( [Total Residual] - [Residual PM], [Residual PM] )
Residual 3M Avg =
    AVERAGEX ( DATESINPERIOD ( dim_Date[Date], MAX ( dim_Date[Date] ), -3, MONTH ), [Total Residual] )
```

## Sample data & reproducing the visuals

Running `build_assets.py` generates a synthetic sample dataset (`data/sample_partners.csv` — 24 partners × 6 months: Team, Region, Residual, Transactions) along with both SVGs above — no external dependencies:

```bash
python build_assets.py
```

## Tech

`Power BI` · `DAX` · `Row-Level Security` · `Power Automate`

---

_Portfolio demo. No confidential information is included — every figure is randomly generated._
