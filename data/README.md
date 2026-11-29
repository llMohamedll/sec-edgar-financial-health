# Data documentation — SEC EDGAR XBRL company facts

## Source

| Field | Value |
|---|---|
| Dataset | SEC EDGAR "company facts" (XBRL) |
| API | `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` |
| Ticker list | `https://www.sec.gov/files/company_tickers.json` |
| Retrieved | 2026-11-27 |
| Licence | Public domain (US Government work). SEC requires a descriptive `User-Agent` with contact details |
| Requests | One request per company; no key |
| Raw files | `sec_companyfacts_<TICKER>_20261127.json`, `sec_company-tickers_20261127.json` |

## Companies

| Ticker | Company | CIK | Fiscal year ends |
|---|---|---|---|
| WMT | Walmart Inc. | 0000104169 | late January |
| TGT | Target Corp. | 0000027419 | late January / early February |
| COST | Costco Wholesale | 0000909832 | late August / early September |
| KR | The Kroger Co. | 0000056873 | late January / early February |
| DG | Dollar General Corp. | 0000029534 | late January / early February |

Fiscal year ends differ, so a "2026" row means the fiscal year **ending in calendar 2026** for that
company — August 2026 for Costco, January 2026 for the rest. Cross-company comparisons are therefore
within a few months, not exact.

## File structure

`companyfacts` JSON: `facts.us-gaap.<Tag>.units.USD[]`, each entry carrying `start`, `end`, `val`,
`fy`, `fp`, `form`, `filed`, and sometimes `frame`.

Extraction rule used in the notebook:

1. keep `form == "10-K"` and `fp == "FY"`;
2. flow items (revenue, cost, income) require a duration of 300–400 days; balance-sheet items
   require an instant value (no `start`);
3. de-duplicate by period end, keeping the **latest `filed`** — this is how restatements win.

## Tag mapping actually used

Recorded per company and metric in `data/processed/tag_mapping.csv`, including the number of years
available and the last year the tag was reported.

| Metric | Tags, in priority order |
|---|---|
| revenue | `RevenueFromContractWithCustomerExcludingAssessedTax`, `Revenues`, `SalesRevenueNet` |
| cost of sales | `CostOfGoodsAndServicesSold`, `CostOfRevenue` |
| gross profit | `GrossProfit`, else revenue − cost of sales |
| operating income | `OperatingIncomeLoss` |
| net income | `NetIncomeLoss` |
| current assets | `AssetsCurrent` |
| current liabilities | `LiabilitiesCurrent` |
| equity | `StockholdersEquity` |
| total liabilities | `Liabilities`, else assets − equity |
| assets | `Assets` |

**Known gap:** Kroger's `CostOfRevenue` tag stops in 2012 and the company reports no
`GrossProfit`/`CostOfGoodsAndServicesSold` tag this extraction recognises, so **Kroger has no gross
margin** in the panel. It is left blank rather than filled with a stale or estimated number.

## Derived metrics

| Metric | Formula |
|---|---|
| Gross margin | gross profit ÷ revenue |
| Operating margin | operating income ÷ revenue |
| Net margin | net income ÷ revenue |
| Current ratio | current assets ÷ current liabilities |
| Liabilities / equity | total liabilities ÷ equity |
| ROE | net income ÷ **year-end** equity (not average equity) |
| Revenue CAGR | `(last ÷ first)^(1 / years) − 1`, over each company's own panel |

## Caveats

- **Tag heterogeneity** is the main trap: the same economic line can sit under different tags in
  different filings, and a tag can go stale (Kroger, above). `tag_mapping.csv` is the audit trail.
- **Restatements** appear as multiple entries for one period; latest `filed` wins, which may mix
  originally reported and restated figures across years.
- **Fiscal calendars differ** (Costco's year ends in August).
- **ROE uses year-end equity**, so it can spike when equity falls rather than when profit rises.
- **No market data.** This is accounting health, not valuation — no share price, P/E or market cap.
