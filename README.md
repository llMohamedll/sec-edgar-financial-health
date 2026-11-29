# Financial health of five US discount retailers — SEC EDGAR XBRL

Margins, liquidity, leverage and growth for Walmart, Target, Costco, Kroger and Dollar General,
built from annual 10-K XBRL facts (2016–2026).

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

| Metric | Value |
|---|---|
| Companies | 5 |
| Fiscal years | 2016–2026 (11 years) |
| Strongest (most metric wins) | DG — 3 wins |
| Highest net margin | DG — 3.54% |
| Fastest revenue CAGR | COST — 9.83% |
| Lowest liabilities / equity | COST — 1.49 |
| Highest current ratio | DG — 1.13 |

| Ticker | Revenue (USD bn) | Gross margin % | Operating margin % | Net margin % | Current ratio | Liab/Equity | ROE % | Revenue CAGR % |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| DG | 42.7 | 30.7 | 5.2 | 3.5 | 1.13 | 2.64 | 17.8 | 7.7 |
| TGT | 104.8 | 27.9 | 4.9 | 3.5 | 0.94 | 2.68 | 22.9 | 2.3 |
| WMT | 706.4 | 24.2 | 4.2 | 3.1 | 0.79 | 1.86 | 22.0 | 4.4 |
| COST | 303.2 | 12.8 | 3.9 | 3.0 | 1.06 | 1.49 | 25.8 | 9.8 |
| KR | 147.6 | n/a | 1.3 | 0.7 | 0.80 | 7.43 | 17.1 | 2.8 |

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
