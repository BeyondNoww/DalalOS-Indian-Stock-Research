# dalalos

Python client for DalalOS: NSE/BSE company financials, shareholding, filings, corporate actions, insider trades, FII/DII flows and end-of-day prices.

It wraps the DalalOS REST API (`https://mcp.dalalos.in/v1`). Every method returns the API's JSON unchanged, including `source`, `as_of`, `cached_at`, `stale` and the source links on each row, so you can cite where a figure came from and when.

- Get an API key (free tier, no card): https://dalalos.in/dashboard/keys
- REST reference: https://dalalos.in/docs/rest-api
- Python quickstart: https://dalalos.in/docs/python-quickstart
- Source and issues: https://github.com/BeyondNoww/DalalOS-Indian-Stock-Research/tree/main/python

## Install

```bash
pip install dalalos            # needs only requests
pip install "dalalos[pandas]"  # adds .to_frame()
```

Python 3.9 or newer.

## Example

```python
from dalalos import Client

c = Client()  # reads DALALOS_API_KEY; or Client(api_key="...")
r = c.financials("TCS", period_type="annual", from_fy=2024, to_fy=2026)
for p in r["data"]["periods"]:
    print(p["fiscal_label"], p["income"]["revenue"], p["income"]["net_income"])
```

Output (run on 6 Dec 2026; figures in rupees, from the company's BSE XBRL filings):

```text
FY26 2670210000000.0 494540000000.0
FY25 2553240000000.0 487970000000.0
FY24 2408930000000.0 460990000000.0
```

Each period also carries `source_document_url`, the filing the figures were read from, and the response carries `meta.history` (how far back this company's data goes) and `meta.credits_charged`.

`q` arguments take an NSE symbol, an ISIN or a BSE code. Some BSE-only companies have an empty `nse_symbol`; use their `isin` or `bse_code`.

## Methods

| Method | REST route | Returns |
| --- | --- | --- |
| `search(q, limit)` | `GET /search` | Securities matching a name, NSE symbol, BSE code or ISIN |
| `resolve(q)` | `GET /search` | The first match as one dict (`isin`, `nse_symbol`, `bse_code`, `name`, `sector`) |
| `profile(q)` | `GET /stocks/{q}/profile` | Company identity, market data, business and management |
| `quote(q)` | `GET /stocks/{q}/quote` | Latest end-of-day price, volume, market cap, P/E, P/B, 52-week range |
| `quotes(symbols)` | `GET /quotes` | End-of-day quotes for up to 20 symbols |
| `price_history(q, days, adjusted, interval)` | `GET /stocks/{q}/price-history` | OHLCV bars with delivery %, VWAP, 50/200-day averages |
| `financials(q, period_type, limit, from_fy, to_fy, from_, to, statement_type)` | `GET /stocks/{q}/financials` | P&L, balance sheet, cash flow, TTM, margins, growth, segments |
| `annual_financials(q, ...)`, `quarterly_financials(q, ...)` | `GET /stocks/{q}/financials` | Same, with `period_type` set |
| `financial_versions(q, period_type, limit, statement_type, period_end)` | `GET /stocks/{q}/financials/versions` | Every stored version of a filing (original, revised, re-parsed) |
| `financial_changes(since, limit, revision_kind, after_id)` | `GET /changes/financials` | Filings stored since a time, across all companies |
| `ratios()` | `GET /ratios` | The metric registry used by the screener |
| `screen(sort_by, order, limit, **filters)` | `GET /screen` | Companies passing filters such as `pe_max=20`, `roe_min=0.15`, `sector="Information Technology"` |
| `screen_query(query, dialect, sort_by, order, limit, snapshot_id)` | `POST /screen/query` | Companies matching an expression such as `Return on capital employed > 22%` |
| `shareholding(q, limit, from_, to, from_fy, to_fy)` | `GET /stocks/{q}/shareholding` | Promoter, FII, DII and public holding by quarter, with BSE source links |
| `pledge_trend(q, limit)` | `GET /stocks/{q}/pledge-trend` | Promoter pledge by quarter |
| `events(q, days, from_, to, category, limit, cursor)` (alias `announcements`) | `GET /stocks/{q}/events` | BSE corporate announcements with the filing PDF link |
| `documents(q, days, from_, to, document_type, limit, cursor)` | `GET /stocks/{q}/documents` | Results, annual reports, presentations, call transcripts, by type |
| `corporate_actions(q, years, from_, to, types)` | `GET /stocks/{q}/corporate-actions` | Splits, bonuses, dividends, buybacks with ex-dates and source links |
| `dividends(q, years, from_, to)` | `GET /stocks/{q}/dividends` | Dividend history, trailing yield and payout |
| `insider_trades(symbol, days, from_, to, category, side, min_value_inr, include_derivatives, group_by, limit)` | `GET /insider-trades` | SEBI PIT insider buys, sells and pledges, market-wide or for one company |
| `bulk_block_deals(q, deal_type, exchange, days, from_date, to_date, cursor, limit)` | `GET /stocks/{q}/bulk-block-deals` | NSE and BSE bulk and block deals |
| `fii_dii(from_, to, segment)` | `GET /market-fii-dii-flow` | Daily FII and DII cash-market buy, sell and net (Rs crore) |
| `freshness()` | `GET /freshness` | When each dataset was last refreshed |
| `get(path, **params)`, `post(path, body)` | any `/v1` route | For routes without a named method, for example `c.get("/indices")` |

Python reserves `from`, so date ranges take `from_` and send it as `from`.

### Paging

These iterators follow the API's cursor and yield one row at a time:

```python
for e in c.iter_events("RELIANCE", from_="2024-01-01", to="2026-11-30"):
    print(e["filed_at"], e["subject"])
```

| Iterator | Follows |
| --- | --- |
| `iter_events(q, ...)` (alias `iter_announcements`) | `meta.next_cursor` |
| `iter_documents(q, ...)` | `meta.next_cursor` |
| `iter_bulk_block_deals(q, ...)` | `next_cursor` while `has_more` |
| `iter_financial_changes(since, ...)` | `next_since` and `next_after_id` while `has_more` |

On ranged events and documents, pages after the first cost no credit.

### pandas

```python
df = c.price_history("TCS", days=10).to_frame()
print(df[["date", "close", "volume"]].tail(3).to_string(index=False))
```

```text
      date  close  volume
2026-12-02 2522.3 3530115
2026-12-03 2500.0 2581082
2026-12-04 2546.0 3788761
```

`to_frame()` picks the row list inside `data` (`bars`, `periods`, `results`, `events`, ...) and flattens nested fields, so financials give columns such as `income.revenue`. Pass `key=` to choose another list. `dalalos.to_frame(response)` does the same as a function.

## More output (run on 6 Dec 2026)

```python
r = c.quote("TCS")
print(r["data"]["price"], r["as_of"], r["source"])
# 2546.0 2026-12-04 nse-bhavcopy

for q in c.shareholding("TCS", limit=2)["data"]["periods"]:
    print(q["period_end"], q["promoter_pct"], q["fii_pct"], q["dii_pct"], q["source_url"])
# 2026-09-30 71.77 9.01 13.57 https://www.bseindia.com/corporates/shpSecurities?scripcd=532540&qtrid=131.00
# 2026-06-30 71.77 9.06 13.47 https://www.bseindia.com/corporates/shpSecurities?scripcd=532540&qtrid=130.00

for d in c.fii_dii(from_="2026-12-03", to="2026-12-05")["data"]["results"]:
    print(d["trade_date"], d["fii_net"], d["dii_net"])
# 2026-12-03 -1096.08 18.03
# 2026-12-04 -456.31 743.19

for a in c.corporate_actions("TCS", years=2)["data"]["actions"][:2]:
    print(a["ex_date"], a["event_type"], a["sub_type"], a["amount"])
# 2026-10-14 dividend interim 12.0
# 2026-07-15 dividend interim 12.0
```

## Errors

Errors raise a typed exception carrying `status`, `reason_code`, the API's `message` and the parsed `body`:

| Status | Exception | Meaning |
| --- | --- | --- |
| 400 | `BadRequestError` | A parameter is wrong; the message names it |
| 401 | `AuthenticationError` | Key missing, mistyped or revoked |
| 402 | `QuotaExceededError` | Credits used up or too low; has `credits_needed`, `credits_remaining` |
| 403 | `PermissionDeniedError` | The plan does not include this route |
| 404 | `NotFoundError` | No company matches the symbol, ISIN or BSE code |
| 409 | `ConflictError` | For example `snapshot_expired` while paging a screen |
| 429 | `RateLimitError` | Too many requests; has `retry_after` from the `Retry-After` header |
| 5xx | `ServerError` | The service could not answer |

All inherit from `DalalOSError`. On 429 the client waits for `Retry-After` and retries up to `max_retries` times (default 2) before raising.

```python
from dalalos import Client, NotFoundError

try:
    Client().quote("ZZZNOTACOMPANY")
except NotFoundError as e:
    print(e.status, e.reason_code)  # 404 not_found
```

## Limits

- End-of-day prices and exchange filings. No live ticks, no intraday data, no order placement.
- Price history: `days` up to 1825 and at most 750 bars per call; a longer daily window comes back as weekly bars.
- Financials and shareholding ranges (`from_fy`/`to_fy` or `from_`/`to`) span at most 10 years. How far back data goes depends on the company: TCS annual figures start at FY22, for example. `meta.history` reports it.
- FII/DII: at most 366 days per call; data starts 2006-04-04.
- `screen` returns at most 100 rows; `quotes` takes at most 20 symbols.
- Each call uses credits; a ranged call can use more than one. The response reports `meta.credits_charged` where it applies. Credits per plan: https://dalalos.in/pricing

Showing data publicly needs Business+ and covers filings data only. See [display rights](https://dalalos.in/docs/display-rights).

Not investment advice. DalalOS returns reported facts and mechanically computed ratios; it does not issue buy or sell calls.

## Licence

MIT. The client code is MIT licensed; the hosted service and the data it returns are governed by the DalalOS terms (https://dalalos.in/terms).
