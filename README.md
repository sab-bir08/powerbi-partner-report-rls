# Power BI Partner Performance Report — Row-Level Security

A Power BI report that gives regional sales managers a self-service view of partner performance, while ensuring each manager only ever sees their **own team's accounts**.

## Overview

- Interactive report tracking partner/merchant performance KPIs
- **DAX-based Row-Level Security (RLS)** — each manager role is filtered to its own territory/team
- Slicers for partner, territory, and time-based analysis
- **Automated dataset refreshes** scheduled across the working day via Power Automate

## Highlights

- RLS roles implemented with DAX filters mapped to the sales hierarchy
- Designed to be robust to name/format variations in the source "Partner Manager" field
- Multiple scheduled refreshes (Mon–Fri) keep the report current with no manual intervention

## Tech Stack

`Power BI` · `DAX` · `Row-Level Security` · `Power Automate`

---

> **Note:** Portfolio summary — the underlying data model, credentials, and business data are confidential and not included here.
