# Testing

Two suites live in `tests/`:

- `test_client.py`: 47 unit tests with a fake `requests` session. They check that each method calls the right route with the right parameter names, that the response body is returned unchanged, the typed exceptions for 400/401/402/403/404/409/429/5xx, `Retry-After` handling on 429, the cursor iterators and `to_frame()`. No network.
- `test_live.py`: 26 smoke tests against `https://mcp.dalalos.in/v1`, skipped unless `DALALOS_API_KEY` is set. The whole file uses about 30 credits.

```bash
pip install -e ".[pandas,test]"
pytest tests/test_client.py
DALALOS_API_KEY=... pytest tests/test_live.py -v
```

## Live run, 6 Dec 2026

Run twice: from the source tree (Python 3.9.25), then from the built wheel `dalalos-0.1.0-py3-none-any.whl` installed in a fresh Python 3.9.25 virtual environment. Both runs: 73 passed (47 unit, 26 live).

| Method | Live call | Result |
| --- | --- | --- |
| `search` | `search("tata consultancy", limit=3)` | TCS returned (ISIN INE467B01029, BSE 532540) |
| `resolve` | `resolve("TCS")` | One dict with `isin` and `bse_code` |
| `quote` | `quote("TCS")` | Price 2546.0, `as_of` 2026-12-04, source `nse-bhavcopy` |
| `quote` (BSE-only) | `quote("543895")` | Quote by BSE code; `nse_symbol` empty |
| `quotes` | `quotes(["TCS", "INFY"])` | Two rows, one per symbol |
| `profile` | `profile("INFY")` | `identity`, `market`, `fundamentals`, ... |
| `financials` (annual, range) | `financials("TCS", period_type="annual", from_fy=2024, to_fy=2026)` | FY26, FY25, FY24 with `source_document_url`; `meta.credits_charged` 2. With `from_fy=2022` the history note says TCS data starts 2022-03-31 |
| `quarterly_financials` | `quarterly_financials("INFY", limit=2)` | Two quarterly periods |
| `financial_versions` | `financial_versions("TCS", period_type="annual", limit=2)` | `versions` list |
| `financial_changes` | `financial_changes(since=<7 days ago>, limit=2)` | `changes`, `has_more`, `next_since`, `next_after_id` |
| `iter_financial_changes` | first 3 rows, `limit=2` | 3 distinct `version_id`s across 2 pages |
| `ratios` | `ratios()` | Metric registry with more than 10 metrics |
| `screen` | `screen(sector="Information Technology", roe_min=0.25, limit=3)` | TCS, INFY, OFSS; 20 matches |
| `screen_query` | `screen_query("Return on capital employed > 22% AND Market Capitalization > 500", limit=3)` | 3 rows, `pagination.snapshot_id` set |
| `shareholding` | `shareholding("TCS", limit=2)` | 2026-09-30: promoter 71.77, FII 9.01, DII 13.57, BSE `source_url` |
| `pledge_trend` | `pledge_trend("TCS", limit=2)` | Two periods |
| `events` | `events("RELIANCE", days=30, limit=3)` | `events` list, `meta.next_cursor` set |
| `iter_events` | first 5 rows, `days=60, limit=3` | 5 distinct `news_id`s across 2 pages |
| `documents` | `documents("RELIANCE", document_type="annual_report", limit=2)` | Every row has `source_url` |
| `iter_documents` | first 3 rows, `days=120, limit=2` | 3 rows across 2 pages |
| `corporate_actions` | `corporate_actions("TCS", years=3)` | Dividends with `ex_date` and BSE `source_url` |
| `dividends` | `dividends("TCS", years=2)` | `dividends`, `annual_totals`, `dividend_yield` |
| `insider_trades` | `insider_trades(days=30, limit=3)` | `results`, `from_date`, `total_matched` |
| `bulk_block_deals` | `bulk_block_deals("RELIANCE", exchange="all", days=1825, limit=2)` | Two deals, `has_more` true, `next_cursor` set |
| `iter_bulk_block_deals` | first 3 rows, `limit=2` | 3 rows across 2 pages |
| `fii_dii` | `fii_dii(from_="2026-11-24", to="2026-12-05")` | Daily rows with `fii_net`, `dii_net` |
| `price_history` + `to_frame()` | `price_history("TCS", days=10)` | 7 daily bars; DataFrame with `close` |
| `price_history` (long) | `price_history("TCS", days=1825)` | `interval` weekly, 261 bars, `resampled_reason` set |
| `freshness` | `freshness()` | Dataset refresh status |
| `NotFoundError` | `quote("ZZZNOTACOMPANY")` | 404 `not_found` raised |
| `AuthenticationError` | `quote` with an invalid key | 401 raised |

## Not covered live

- `post()` and `get()` with routes other than those above (covered by unit tests).
- `RateLimitError`, `QuotaExceededError`, `PermissionDeniedError`, `ConflictError` and `ServerError`: unit tests only, since triggering them live would spend credits or need another plan.
- `screen_query` paging with `snapshot_id` across a refresh (409 `snapshot_expired`).
- Ranged `iter_events` / `iter_documents` over several years (costs more credits); the cursor logic is the same as the trailing-window run above.
