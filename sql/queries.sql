-- SEC EDGAR financial-health queries (SQLite dialect).
-- Table financials(ticker, fiscal_year, fiscal_year_end, revenue, gross_profit, operating_income,
--   net_income, current_assets, current_liabilities, equity, liabilities, assets,
--   gross_margin_pct, operating_margin_pct, net_margin_pct, current_ratio, debt_to_equity, roe_pct)
-- Table cagr(ticker, first_year, last_year, years, revenue_cagr_pct)

-- name: latest_metrics
SELECT ticker, fiscal_year,
       ROUND(revenue / 1e9, 1)        AS revenue_bn,
       gross_margin_pct, operating_margin_pct, net_margin_pct,
       current_ratio, debt_to_equity, roe_pct
FROM   financials
WHERE  fiscal_year = (SELECT MAX(fiscal_year) FROM financials)
ORDER  BY net_margin_pct DESC;

-- name: five_year_trend
SELECT ticker, fiscal_year,
       ROUND(revenue / 1e9, 1)  AS revenue_bn,
       net_margin_pct,
       roe_pct,
       current_ratio
FROM   financials
ORDER  BY ticker, fiscal_year;

-- name: strength_score
WITH latest AS (
    SELECT * FROM financials
    WHERE fiscal_year = (SELECT MAX(fiscal_year) FROM financials)
),
ranked AS (
    SELECT ticker,
           RANK() OVER (ORDER BY net_margin_pct DESC)   AS r_net,
           RANK() OVER (ORDER BY operating_margin_pct DESC) AS r_op,
           RANK() OVER (ORDER BY roe_pct DESC)          AS r_roe,
           RANK() OVER (ORDER BY current_ratio DESC)    AS r_liq,
           RANK() OVER (ORDER BY debt_to_equity ASC)    AS r_lev
    FROM   latest
)
SELECT ticker,
       r_net, r_op, r_roe, r_liq, r_lev,
       (CASE WHEN r_net = 1 THEN 1 ELSE 0 END
      + CASE WHEN r_op  = 1 THEN 1 ELSE 0 END
      + CASE WHEN r_roe = 1 THEN 1 ELSE 0 END
      + CASE WHEN r_liq = 1 THEN 1 ELSE 0 END
      + CASE WHEN r_lev = 1 THEN 1 ELSE 0 END) AS wins
FROM   ranked
ORDER  BY wins DESC, r_net ASC;

-- name: leverage_trend
SELECT ticker, fiscal_year, debt_to_equity, current_ratio
FROM   financials
WHERE  fiscal_year >= (SELECT MAX(fiscal_year) - 2 FROM financials)
ORDER  BY ticker, fiscal_year;
