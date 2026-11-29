# Project report — financial health of five discount retailers (SEC XBRL)

## 1. Question

Among five companies in one sector, which is financially strongest, and how did that change over
five or more years? Sector: US discount / warehouse retail.

## 2. Data

| Item | Value |
|---|---|
| Source | SEC EDGAR company-facts API (XBRL) |
| Retrieval | 2026-11-27, public domain |
| Companies | WMT, TGT, COST, KR, DG (CIKs in `data/README.md`) |
| Panel | 2016–2026, 11 distinct fiscal years |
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
| Strongest (most wins) | DG — 3 of 5 |
| Highest net margin | DG — 3.54% |
| Fastest revenue CAGR | COST — 9.83% |
| Lowest liabilities/equity | COST — 1.49 |
| Highest current ratio | DG — 1.13 |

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
