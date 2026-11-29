#!/usr/bin/env python3
"""Generate README.md and reports/project_report.md from outputs/key_metrics.csv (P3)."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
m = dict(pd.read_csv(OUT / "key_metrics.csv").set_index("metric")["value"])
latest = pd.read_csv(ROOT / "data" / "processed" / "latest_metrics.csv")
cagr = pd.read_csv(ROOT / "data" / "processed" / "revenue_cagr.csv").set_index("ticker")
findings = (OUT / "readme_findings.md").read_text().strip()

rows = "\n".join(
    f"| {r.ticker} | {r.revenue_bn:,.1f} | {(f'{r.gross_margin_pct:.1f}' if pd.notna(r.gross_margin_pct) else 'n/a')} "
    f"| {r.operating_margin_pct:.1f} | {r.net_margin_pct:.1f} | {r.current_ratio:.2f} "
    f"| {r.debt_to_equity:.2f} | {r.roe_pct:.1f} | {cagr.loc[r.ticker, 'revenue_cagr_pct']:.1f} |"
    for r in latest.itertuples()
)

readme = f"""# Financial health of five US discount retailers — SEC EDGAR XBRL

Margins, liquidity, leverage and growth for Walmart, Target, Costco, Kroger and Dollar General,
built from annual 10-K XBRL facts ({m['first_fiscal_year']}–{m['last_fiscal_year']}).

## Question

Among five companies in one sector, which is financially strongest, and how did that change over
five or more years?

## Data

SEC EDGAR company-facts API, free and keyless (a descriptive `User-Agent` is required), retrieved
2026-11-27. Five retailers from the same sector, so margins and leverage are comparable. Tag
mapping, fiscal calendars, restatement handling and known gaps:
[`data/README.md`](data/README.md).

## Method

1. **Extract** annual `10-K` / `FY` facts with an explicit tag priority per metric; the tag actually
   used is recorded per company in [`data/processed/tag_mapping.csv`](data/processed/tag_mapping.csv).
2. **De-duplicate** by period end, keeping the latest filing, so restatements replace originals.
3. **Compute** gross / operating / net margin, current ratio, liabilities÷equity, ROE (year-end
   equity) and revenue CAGR over each company's own panel.
4. **Rank** in SQLite ([`sql/queries.sql`](sql/queries.sql)): latest-year metrics, five-year trend,
   and a strength score = number of the five ranked metrics each company leads.

"Strength" here is deliberately simple and auditable: it counts per-metric first places (ties count
for both companies). It is not a composite index with hidden weights.

## Key findings

{findings}

| Ticker | Revenue (USD bn) | Gross margin % | Operating margin % | Net margin % | Current ratio | Liab/Equity | ROE % | Revenue CAGR % |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
{rows}

Kroger has no gross margin: its cost-of-sales tag stops in 2012 and no recognised gross-profit tag
replaces it (see `data/README.md`). The blank is deliberate.

## Dashboard

![Financial health dashboard](outputs/dashboard.png)

Interactive: <https://llmohamedll.github.io/sec-edgar-financial-health/outputs/dashboard.html>

SQL output, rendered from the same queries:

![SQL results](outputs/sql_results.png)

## How to run

```bash
git clone https://github.com/llMohamedll/sec-edgar-financial-health.git
cd sec-edgar-financial-health
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# the 5 raw companyfacts JSON files are committed; no key needed
jupyter lab notebooks/01_analysis.ipynb
python scripts/make_docs.py
```

The notebook runs offline against `data/raw/`. To refresh, request
`https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` with a `User-Agent` containing your
email (SEC requires it).

## Limitations

- **Tag heterogeneity.** The same line item can sit under different XBRL tags across filers, and a
  tag can go stale. Every mapping decision is recorded, and gaps stay blank instead of being filled.
- **Fiscal calendars differ.** Costco's year ends in August; the others in January/February. A
  "2026" row is a fiscal year ending in 2026, not a calendar year.
- **ROE uses year-end equity**, not average equity, so a shrinking equity base can inflate it.
- **Restatements.** Latest-filed value wins per period, which can mix originally reported and
  restated figures across the panel.
- **Accounting health, not valuation.** No share price, market cap or P/E — a cheap company can look
  strong here and still be a poor investment.
- **Sector scope.** Five discount retailers is a small, specific sample; nothing here generalises to
  other sectors.
- **No investment advice.**

## Sources and licences

- **Data**: U.S. Securities and Exchange Commission, EDGAR company facts (XBRL) —
  <https://www.sec.gov/edgar/sec-api-documentation> — public domain (US Government work).
- **Code**: MIT, see [`LICENSE`](LICENSE).
- **Tools**: Python (pandas, Plotly, matplotlib), SQLite. No paid services.
"""
(ROOT / "README.md").write_text(readme)

report = f"""# Project report — financial health of five discount retailers (SEC XBRL)

## 1. Question

Among five companies in one sector, which is financially strongest, and how did that change over
five or more years? Sector: US discount / warehouse retail.

## 2. Data

| Item | Value |
|---|---|
| Source | SEC EDGAR company-facts API (XBRL) |
| Retrieval | 2026-11-27, public domain |
| Companies | WMT, TGT, COST, KR, DG (CIKs in `data/README.md`) |
| Panel | {m['first_fiscal_year']}–{m['last_fiscal_year']}, {m['fiscal_years_covered']} distinct fiscal years |
| Facts extracted | `data/interim/edgar_facts_long.csv` |

## 3. Method

Extraction keeps `form = 10-K`, `fp = FY`, durations of 300–400 days for flows and instants for
balances, then keeps the latest filing per period. Tag priority per metric and the mapping actually
used are in `data/README.md` and `data/processed/tag_mapping.csv`.

Metrics: gross, operating and net margin; current ratio; total liabilities ÷ equity; ROE on year-end
equity; revenue CAGR over each company's panel.

Strength score: rank the five companies on each of five metrics in the latest year (net margin,
operating margin, ROE, current ratio, leverage) and count first places; ties count for both.

## 4. Results

| Metric | Value |
|---|---|
| Strongest (most wins) | {m['strongest_company']} — {m['strongest_wins']} of 5 |
| Highest net margin | {m['highest_net_margin']} — {m['highest_net_margin_pct']}% |
| Fastest revenue CAGR | {m['fastest_revenue_cagr']} — {m['fastest_revenue_cagr_pct']}% |
| Lowest liabilities/equity | {m['lowest_debt_to_equity']} — {m['lowest_debt_to_equity_value']} |
| Highest current ratio | {m['highest_current_ratio']} — {m['highest_current_ratio_value']} |

Full latest-year table: `data/processed/latest_metrics.csv`. Ranking: `strength_score.csv`.

## 5. Interpretation

The five companies split into two models. Costco runs the lowest gross margin (12.8%) but the
highest ROE (25.8%) and the strongest balance sheet (liabilities/equity 1.49) — a membership-and-
volume model. Dollar General and Target run richer gross margins (~31% and ~28%) but thinner
liquidity and more leverage. Walmart, the largest by revenue, sits mid-pack on every measure.

That split is why a single "strongest" label is fragile: DG wins three of five metrics on the
latest year, Costco wins two and leads the growth and leverage measures. The honest reading is
**Costco for balance-sheet strength and growth, DG/TGT for margin, Walmart for scale** — and the
ranking is sensitive to which metrics are counted.

Over the panel, margins compressed industry-wide in the 2022–2023 inflation period and partly
recovered by 2025–2026; the chart in `outputs/charts/net_margin.png` shows the shape per company.

## 6. Limitations

Tag heterogeneity (with the Kroger gross-margin gap as the concrete example), differing fiscal
year ends, year-end rather than average equity for ROE, latest-filed restatement handling, and no
valuation data. Full list in the README. Not investment advice.

## 7. Interview questions and answers

**How do you compare companies whose fiscal years differ?** By labelling each period with the
calendar year in which the fiscal year ends and stating the offset; Costco's "2026" is August 2026
versus January 2026 for the others. For a stricter comparison you would align to trailing twelve
months.

**Why keep the latest filing rather than the original?** Because restatements supersede the original
numbers; keeping the original would quote figures the company itself has withdrawn. The trade-off is
that different years may mix restated and as-first-reported values.

**Why not build a single weighted score?** Any weighting is a judgement call that hides assumptions.
Counting first places across clearly defined metrics is easy for a reader to audit and to disagree
with.

**Why is Kroger's gross margin blank?** Its cost-of-revenue tag stops in 2012 and the modern filing
exposes no gross profit or cost-of-goods tag this extraction recognises. Estimating it would
fabricate comparability.

## 8. Reproducibility

```bash
pip install -r requirements.txt
jupyter lab notebooks/01_analysis.ipynb
python scripts/make_docs.py
```
"""
(ROOT / "reports" / "project_report.md").write_text(report)
print("wrote README.md and reports/project_report.md")
