# Indian stock market (NSE/BSE) MCP server

[![PyPI dalalos-mcp](https://img.shields.io/pypi/v/dalalos-mcp?label=dalalos-mcp)](https://pypi.org/project/dalalos-mcp/) [![PyPI dalalos](https://img.shields.io/pypi/v/dalalos?label=dalalos)](https://pypi.org/project/dalalos/)

**DalalOS is a hosted Indian stock market (NSE/BSE) MCP server.** It gives Claude, ChatGPT, Cursor, Claude Code, Windsurf and other MCP clients 59 tools for company and market data: quotes, financials and ratios, shareholding and promoter pledge, corporate filings (facts with the source page and verbatim quote), order book and other operating metrics for the companies that disclose and are indexed, screens, FII/DII flows, F&O positioning, IPOs, corporate actions and macro series. Each response carries its source and a freshness date. It returns reported facts and mechanically-computed ratios, never a buy/sell call.

You do not need a brokerage account, a data-terminal subscription or an API key. Add the URL to your client, sign in once with Google or an emailed code, and you are on the free tier.

- MCP endpoint (streamable HTTP): `https://mcp.dalalos.in/mcp`
- [Connect your MCP client](https://dalalos.in/connect?utm_source=github&utm_medium=referral&utm_campaign=mcp_directory) with OAuth, or use a DalalOS bearer key if your client requires one.
- [Use the Indian stock market REST API](https://dalalos.in/docs/rest-api?utm_source=github&utm_medium=referral&utm_campaign=mcp_directory) from your own code.
- MCP Registry name: `in.dalalos/mcp`
- PyPI: [`dalalos-mcp`](https://pypi.org/project/dalalos-mcp/) (connection helper and stdio proxy) and [`dalalos`](https://pypi.org/project/dalalos/) (Python client for the [REST API](#rest-api))
- Free to start, no card: https://dalalos.in/pricing

> **Not investment advice.** DalalOS provides market data and mechanically-computed measures from public filings and exchanges. It does not issue recommendations, target prices or trading signals, and it is not a SEBI-registered investment advisor. See [boundaries](#boundaries).

## Connect

DalalOS uses OAuth: add the URL, sign in once in the browser window your client opens, and you are on the free tier. No API key is needed for the clients below. The server URL is always:

```text
https://mcp.dalalos.in/mcp
```

### Claude (claude.ai and Claude Desktop)

Open **Settings → Connectors → Add custom connector**, paste the URL above, choose **Connect**, then complete the DalalOS sign-in window and start a new chat.

### Claude Code

```bash
claude mcp add --transport http dalalos https://mcp.dalalos.in/mcp
```

Then run `/mcp` inside Claude Code to finish the browser sign-in.

Or install it as a plugin:

```bash
/plugin marketplace add BeyondNoww/DalalOS-Indian-Stock-Research
/plugin install dalalos@dalalos
```

### ChatGPT

The easiest way is the published plugin: [open DalalOS in ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_6aded6de90f081918717da5227322e16), select **Install plugin**, and sign in to DalalOS when prompted (Google, or a code we email you). It is published for ChatGPT users in India.

If the plugin is not available to you, add the server manually. ChatGPT does not use a JSON config file for this: in ChatGPT open **Plugins → Create Plugin**, choose **Server URL**, enter `https://mcp.dalalos.in/mcp`, select **OAuth**, create the plugin and complete the DalalOS sign-in window. Then start a new chat and select the plugin.

### Cursor

Add to `.cursor/mcp.json` (project) or `~/.cursor/mcp.json` (global), then choose OAuth when Cursor offers it:

```json
{
  "mcpServers": {
    "dalalos": {
      "url": "https://mcp.dalalos.in/mcp"
    }
  }
}
```

### VS Code

Add to `.vscode/mcp.json`:

```json
{
  "servers": {
    "dalalos": {
      "type": "http",
      "url": "https://mcp.dalalos.in/mcp"
    }
  }
}
```

### Gemini CLI

```bash
gemini extensions install https://github.com/BeyondNoww/DalalOS-Indian-Stock-Research
```

Complete the DalalOS sign-in when Gemini CLI prompts for it.

### Codex

```bash
codex mcp add dalalos --url https://mcp.dalalos.in/mcp
codex mcp login dalalos
```

### Windsurf

Add to `~/.codeium/windsurf/mcp_config.json`, restart Windsurf, then complete the DalalOS sign-in when it opens:

```json
{
  "mcpServers": {
    "dalalos": {
      "serverUrl": "https://mcp.dalalos.in/mcp"
    }
  }
}
```

Windsurf names the remote-URL field `serverUrl`, not `url`.

### Cline

Add to `cline_mcp_settings.json` (Cline's MCP settings). This form uses a DalalOS API key from https://dalalos.in/dashboard/keys:

```json
{
  "mcpServers": {
    "dalalos": {
      "type": "streamableHttp",
      "url": "https://mcp.dalalos.in/mcp",
      "headers": { "Authorization": "Bearer <your DalalOS API key>" }
    }
  }
}
```

### Command-only clients (uvx or pip)

Clients that can only launch a local command, such as the Claude Desktop config file, can run the stdio proxy from the [`dalalos-mcp`](https://pypi.org/project/dalalos-mcp/) package. It forwards to the hosted server and needs an API key from https://dalalos.in/dashboard/keys:

```json
{
  "mcpServers": {
    "dalalos": {
      "command": "uvx",
      "args": ["dalalos-mcp", "proxy"],
      "env": { "DALALOS_API_KEY": "<your DalalOS API key>" }
    }
  }
}
```

Without `uv`, run `pip install dalalos-mcp` and use `"command": "dalalos-mcp"` with the same `args` and `env`. Two helper commands: `uvx dalalos-mcp check` confirms the hosted endpoint answers, and `uvx dalalos-mcp config <client>` prints a connection snippet for `claude`, `claude-code`, `codex`, `chatgpt`, `cursor`, `generic` or `stdio`.

### Any other MCP client

Use the client's own schema for a remote streamable-HTTP server. The generic shape is:

```json
{
  "mcpServers": {
    "dalalos": {
      "url": "https://mcp.dalalos.in/mcp"
    }
  }
}
```

Only if a client cannot complete OAuth and requires a Bearer header, create an API key in your DalalOS account and send `Authorization: Bearer <your DalalOS API key>`. Never commit or share a key. More client guides (Zed, Kiro, OpenCode): https://dalalos.in/connect.

### Check it works

> Use DalalOS to fetch the latest available quote and company profile for Reliance Industries. Tell me which DalalOS tools you called, the source of the data, and its freshness date. Do not use web search.

A working connection names the DalalOS tools it called and returns source and freshness metadata.

## REST API

The same data is available over plain HTTPS for scripts, notebooks, backends and your own agents. One DalalOS API key works for both REST and MCP; REST and MCP credits are counted separately.

- Base URL: `https://mcp.dalalos.in/v1`
- Auth header: `Authorization: Bearer <your DalalOS API key>` (keys start with `isk_live_`)
- Create a key (free tier, no card): https://dalalos.in/dashboard/keys
- Python client: `pip install dalalos` ([PyPI](https://pypi.org/project/dalalos/), [source](python/))
- Full reference with every route: https://dalalos.in/docs/rest-api

`{q}` takes an NSE symbol, an ISIN or a BSE code. Some BSE-only companies have an empty `nse_symbol`; use their `isin` or `bse_code`.

### Datasets

| Route | Returns | History |
| --- | --- | --- |
| `GET /search?q=` | Securities by name, NSE symbol, BSE code or ISIN | Current listings |
| `GET /stocks/{q}/quote`, `GET /quotes?symbols=` | Latest end-of-day price, volume, market cap, P/E, P/B, 52-week range (up to 20 symbols per batch) | Latest session |
| `GET /stocks/{q}/price-history` | OHLCV bars with delivery %, VWAP, 50/200-day averages | `days` up to 1825; at most 750 bars, so a longer daily window comes back weekly |
| `GET /stocks/{q}/financials` | P&L, balance sheet, cash flow, TTM, margins, growth, segments; each period links its source filing | Quarterly, annual or half-yearly; `from_fy`/`to_fy` span up to 10 years; start date depends on the company (TCS annual from FY22) |
| `GET /stocks/{q}/financials/versions`, `GET /changes/financials` | Each stored version of a filing; filings stored since a time, across all companies | Changes feed: last 30 days |
| `GET /screen`, `POST /screen/query`, `GET /ratios` | Companies passing filters (`pe_max=20`, `roe_min=0.15`, `sector=Information Technology`) or a Screener.in-style expression; the metric registry | Latest close; up to 100 rows per page |
| `GET /stocks/{q}/shareholding`, `GET /stocks/{q}/pledge-trend` | Promoter, FII, DII and public holding by quarter, with the BSE source page; promoter pledge | Up to 40 quarters with a range of up to 10 years |
| `GET /stocks/{q}/events` | BSE corporate announcements (SEBI Reg-30) with the filing PDF | From 2018-04-04; ranges up to 10 years, cursor-paged |
| `GET /stocks/{q}/documents` | Results, annual reports, presentations, call transcripts, by type, with `source_url` | Ranges up to 10 years, cursor-paged |
| `GET /stocks/{q}/corporate-actions`, `GET /stocks/{q}/dividends` | Splits, bonuses, dividends, buybacks with ex-dates and source links | `years` up to 20, or a range up to 10 years |
| `GET /insider-trades` | SEBI PIT insider buys, sells and pledges, market-wide or for one company | Windows up to 365 days |
| `GET /stocks/{q}/bulk-block-deals` | NSE and BSE bulk and block deals | `days` up to 1825, cursor-paged (`has_more`, `next_cursor`) |
| `GET /market-fii-dii-flow` | Daily FII and DII cash-market buy, sell and net (Rs crore) | From 2006-04-04; up to 366 days per call |

Ranged history is also clipped to your plan (Free 3 years, Plus 5, Pro and above 10); `meta.history` in the response says what was served. A ranged call can use more than one credit; `meta.credits_charged` reports it. Credits per plan: https://dalalos.in/pricing.

Every response uses the envelope described under [Response envelope](#response-envelope). Errors carry a `reason_code`: 400 `bad_request`, 401 `unauthorized`, 402 `quota_exceeded`, 403 `surface_not_in_plan`, 404 `not_found`, 409 (for example `snapshot_expired`), 429 `rate_limited` with a `Retry-After` header.

### Examples

All of these were run on 6 Dec 2026. Responses are trimmed.

```bash
export DALALOS_API_KEY="<your DalalOS API key>"
pip install dalalos
```

```python
from dalalos import Client
c = Client()  # reads DALALOS_API_KEY
```

#### Quote (end of day)

```bash
curl -H "Authorization: Bearer $DALALOS_API_KEY" "https://mcp.dalalos.in/v1/stocks/TCS/quote"
```

```json
{
  "status": "success",
  "data": {
    "isin": "INE467B01029",
    "nse_symbol": "TCS",
    "price": 2546.0,
    "change": 46.0,
    "pct_change": 1.84,
    "market_cap": 9211650820830.0,
    "pe": 17.8491
  },
  "source": "nse-bhavcopy",
  "as_of": "2026-12-04",
  "stale": false,
  "freshness": {
    "reason_text": "Closing price for Friday 4 Dec 2026, the latest trading session on file. No later session is on file. This is not a live price."
  }
}
```

```python
r = c.quote("TCS")
print(r["data"]["price"], r["as_of"], r["source"])
# 2546.0 2026-12-04 nse-bhavcopy
```

#### Financial statements

```bash
curl -H "Authorization: Bearer $DALALOS_API_KEY" \
  "https://mcp.dalalos.in/v1/stocks/TCS/financials?period_type=annual&from_fy=2024&to_fy=2026"
```

```json
{
  "status": "success",
  "data": {
    "nse_symbol": "TCS",
    "period_type": "annual",
    "currency": "INR",
    "periods": [
      {
        "period_end": "2026-03-31",
        "fiscal_label": "FY26",
        "filed_at": "2026-04-09T23:40:10+05:30",
        "source_document_url": "https://www.bseindia.com/XBRLFILES/IFIndasDuplicateUploadDocument/Integrated_Finance_Ind_As_532540_942026234049_IFIndAs.html",
        "income": { "revenue": 2670210000000.0, "net_income": 494540000000.0, "eps": 136.01 }
      }
    ]
  },
  "source": "bse-xbrl",
  "as_of": "2026-03-31",
  "meta": {
    "history": { "effective_from": "2023-04-01", "effective_to": "2026-03-31", "earliest_available": "2022-03-31" },
    "credits_charged": 2
  }
}
```

```python
r = c.financials("TCS", period_type="annual", from_fy=2024, to_fy=2026)
for p in r["data"]["periods"]:
    print(p["fiscal_label"], p["income"]["revenue"], p["income"]["net_income"])
# FY26 2670210000000.0 494540000000.0
# FY25 2553240000000.0 487970000000.0
# FY24 2408930000000.0 460990000000.0
```

Amounts are in rupees.

#### Shareholding pattern

```bash
curl -H "Authorization: Bearer $DALALOS_API_KEY" "https://mcp.dalalos.in/v1/stocks/TCS/shareholding?limit=4"
```

```json
{
  "status": "success",
  "data": {
    "nse_symbol": "TCS",
    "periods": [
      {
        "period_end": "2026-09-30",
        "source_url": "https://www.bseindia.com/corporates/shpSecurities?scripcd=532540&qtrid=131.00",
        "promoter_pct": 71.77,
        "fii_pct": 9.01,
        "dii_pct": 13.57,
        "public_pct": 28.23,
        "fii_pct_change_pp": -0.05
      }
    ]
  },
  "source": "bse-shp",
  "as_of": "2026-09-30"
}
```

```python
for q in c.shareholding("TCS", limit=4)["data"]["periods"]:
    print(q["period_end"], q["promoter_pct"], q["fii_pct"], q["dii_pct"])
# 2026-09-30 71.77 9.01 13.57
# 2026-06-30 71.77 9.06 13.47
# 2026-03-31 71.77 9.66 13.41
# 2025-12-31 71.77 10.37 12.87
```

#### Corporate announcements (filings)

```bash
curl -H "Authorization: Bearer $DALALOS_API_KEY" "https://mcp.dalalos.in/v1/stocks/RELIANCE/events?days=7"
```

```json
{
  "status": "success",
  "data": {
    "nse_symbol": "RELIANCE",
    "source_name": "BSE",
    "count": 2,
    "events": [
      {
        "filed_at": "2026-12-01T16:23:50+05:30",
        "category": "Company Update",
        "filing_type": "other",
        "subject": "Reliance Industries Ltd - 500325 - Disclosure Under Regulation 30 Of The Securities And Exchange Board Of India (Listing Obligations And Disclosure Requirements) Regulations, 2015",
        "attachment_url": "https://www.bseindia.com/xml-data/corpfiling/AttachHis/82bf33a6-11e7-4136-8c94-f66c46967e26.pdf"
      }
    ]
  },
  "source": "bse-announcements",
  "meta": { "credits_charged": 1, "next_cursor": null }
}
```

```python
for e in c.events("RELIANCE", days=7)["data"]["events"]:
    print(e["filed_at"], e["filing_type"], e["attachment_url"])
# 2026-12-01T16:23:50+05:30 other https://www.bseindia.com/xml-data/corpfiling/AttachHis/82bf33a6-11e7-4136-8c94-f66c46967e26.pdf
# 2026-11-30T22:51:56+05:30 other https://www.bseindia.com/xml-data/corpfiling/AttachHis/51a3be29-d00d-49b8-bcef-79293eb0f702.pdf

# A date range pages with a cursor; this iterator follows it
for e in c.iter_events("RELIANCE", from_="2024-01-01", to="2026-11-30"):
    ...
```

#### Corporate actions

```bash
curl -H "Authorization: Bearer $DALALOS_API_KEY" "https://mcp.dalalos.in/v1/stocks/TCS/corporate-actions?years=2"
```

```json
{
  "status": "success",
  "data": {
    "nse_symbol": "TCS",
    "actions": [
      {
        "ex_date": "2026-10-14",
        "event_type": "dividend",
        "sub_type": "interim",
        "amount": 12.0,
        "record_date": "2026-10-14",
        "source_url": "https://www.bseindia.com/xml-data/corpfiling/AttachHis/a56421f2-14fb-4122-b747-ed7ac3072d7d.pdf"
      }
    ]
  },
  "source": "bse-corp-actions",
  "as_of": "2026-12-05"
}
```

```python
for a in c.corporate_actions("TCS", years=2)["data"]["actions"][:3]:
    print(a["ex_date"], a["event_type"], a["sub_type"], a["amount"])
# 2026-10-14 dividend interim 12.0
# 2026-07-15 dividend interim 12.0
# 2026-05-25 dividend final 31.0
```

#### Insider trades (SEBI PIT)

```bash
curl -H "Authorization: Bearer $DALALOS_API_KEY" \
  "https://mcp.dalalos.in/v1/insider-trades?days=7&min_value_inr=10000000&limit=3"
```

```json
{
  "status": "success",
  "data": {
    "from_date": "2026-11-29",
    "to_date": "2026-12-06",
    "category": "promoters",
    "total_matched": 45,
    "results": [
      {
        "nse_symbol": "SWANCORP",
        "name": "SWAN CORP LIMITED",
        "person_category": "promoter_group",
        "side": "buy",
        "shares": 421000,
        "value_inr": 100218552.0,
        "pct_before": 13.27,
        "pct_after": 13.4,
        "trade_from": "2026-12-04",
        "reported_on": "2026-12-05",
        "source": "bse-formc"
      }
    ]
  },
  "source": "bse-pit"
}
```

```python
r = c.insider_trades(days=7, min_value_inr=10_000_000, limit=3)
for t in r["data"]["results"]:
    print(t["trade_from"], t["name"], t["side"], t["value_inr"])
# 2026-12-04 SWAN CORP LIMITED buy 100218552.0
# 2026-12-02 KPI Green Energy Limited buy 3562522500.0
# 2026-12-02 Switching Technologies Gunther Ltd buy 750484000.0
```

#### FII/DII flows

```bash
curl -H "Authorization: Bearer $DALALOS_API_KEY" \
  "https://mcp.dalalos.in/v1/market-fii-dii-flow?from=2026-11-30&to=2026-12-05"
```

```json
{
  "status": "success",
  "data": {
    "segment": "cash",
    "count": 5,
    "results": [
      {
        "trade_date": "2026-12-04",
        "fii_buy": 12452.48,
        "fii_sell": 12908.79,
        "fii_net": -456.31,
        "dii_buy": 16147.01,
        "dii_sell": 15403.82,
        "dii_net": 743.19,
        "source": "nse"
      }
    ]
  },
  "source": "nse",
  "as_of": "2026-12-04"
}
```

```python
for d in c.fii_dii(from_="2026-11-30", to="2026-12-05")["data"]["results"]:
    print(d["trade_date"], d["fii_net"], d["dii_net"])
# 2026-11-30 6305.37 -2305.55
# 2026-12-01 604.06 -119.36
# 2026-12-02 1288.4 2268.03
# 2026-12-03 -1096.08 18.03
# 2026-12-04 -456.31 743.19
```

Amounts are in Rs crore.

#### Price history

```bash
curl -H "Authorization: Bearer $DALALOS_API_KEY" "https://mcp.dalalos.in/v1/stocks/TCS/price-history?days=10"
```

```json
{
  "status": "success",
  "data": {
    "nse_symbol": "TCS",
    "interval": "daily",
    "count": 7,
    "bars": [
      { "date": "2026-12-04", "open": 2520.0, "high": 2562.7, "low": 2519.9, "close": 2546.0, "volume": 3788761, "deliv_pct": 43.05 }
    ]
  },
  "source": "nse-bhavcopy",
  "as_of": "2026-12-04"
}
```

```python
df = c.price_history("TCS", days=10).to_frame()  # pip install "dalalos[pandas]"
print(df[["date", "close", "volume"]].tail(3).to_string(index=False))
#       date  close  volume
# 2026-12-02 2522.3 3530115
# 2026-12-03 2500.0 2581082
# 2026-12-04 2546.0 3788761
```

#### Screen

```bash
curl -H "Authorization: Bearer $DALALOS_API_KEY" \
  "https://mcp.dalalos.in/v1/screen?sector=Information%20Technology&roe_min=0.25&limit=3"
```

```json
{
  "status": "success",
  "data": {
    "filters": { "sector": "Information Technology", "roe_min": 0.25 },
    "match_count": 20,
    "results": [
      { "nse_symbol": "TCS", "name": "Tata Consultancy Services Limited", "roe": 0.4579, "pe": 17.8491 }
    ]
  },
  "source": "indian-stock-mcp",
  "as_of": "2026-12-04"
}
```

```python
r = c.screen(sector="Information Technology", roe_min=0.25, limit=3)
for row in r["data"]["results"]:
    print(row["nse_symbol"], row["roe"], row["pe"])
# TCS 0.4579 17.8491
# INFY 0.3038 15.475
# OFSS 0.4741 23.0533
```

Ratios such as `roe` are fractions (0.25 is 25%).

REST serves end-of-day prices and exchange filings: no live ticks and no order placement. Showing data publicly needs Business+ and covers filings data only; see [display rights](https://dalalos.in/docs/display-rights). Not investment advice.

## Example prompts

Each prompt names the DalalOS tools your assistant should reach for. You do not need to name them; the assistant picks them from the tool descriptions.

| Topic | Example prompt | Tools |
| --- | --- | --- |
| Quotes | "What is Reliance trading at, and where is it versus its 52-week range? Include the data source and freshness timestamp." | `get_stock_quote`, `get_returns` |
| Company filings | "What has Infosys filed with the exchange in the last 30 days? Summarise the latest board-meeting filing and quote the lines from the PDF it is based on." | `get_stock_events`, `get_filing_extract` |
| Past disclosures | "Find the earlier filing where Larsen & Toubro disclosed a prior order value." | `search_company_disclosures`, `get_event_context` |
| Order book and inflow | "What has Larsen & Toubro disclosed about its order book and order inflow? Show the filing behind each figure." | `get_company_operating_metrics`, `get_filing_extract` |
| Quarterly results | "Show TCS quarterly revenue and profit for the last eight quarters, and the quarter-on-quarter margin trend." | `get_financials`, `get_financial_trends` |
| Upcoming results | "Which companies announce results in the next two weeks?" | `get_upcoming_results` |
| Ratios | "Show TCS ROCE, ROE, P/E and debt-to-equity for the last five years." | `get_financials`, `get_valuation_history` |
| Screener | "Find IT-sector stocks with ROE over 20% and PE under 30." For OR logic: "ROCE above 22% and either debt-to-equity under 0.5 or interest coverage above 8." | `screen_stocks`, `screen_by_query`, `run_preset_screen` |
| Peers | "Compare Titan and Kalyan Jewellers on margins and debt-to-equity, and tell me which companies DalalOS treats as Titan's peers." | `get_peer_comparison`, `get_relevant_peers` |
| Shareholding and pledge | "Has promoter pledge in this company changed over the last year? Show promoter, FII, DII and mutual fund holding by quarter." | `get_shareholding`, `get_pledge_trend` |
| Corporate actions and dividends | "List ITC's dividends and corporate actions for the last five years." | `get_corporate_actions`, `get_dividends` |
| FII and DII flows | "What have FIIs and DIIs bought and sold in the cash market over the last ten sessions? Which sectors have foreign portfolio investors been net buying in the latest fortnight?" | `get_market_fii_dii_flow`, `get_sector_fpi_investment` |
| F&O positioning | "Show NIFTY open interest and put-call ratio, FII and client positioning in index futures, and today's F&O ban list." | `get_derivatives_positioning`, `get_fo_participant_activity`, `get_fno_ban_list` |
| IPOs | "Which IPOs are open or upcoming?" | `get_ipos` |
| Management commentary | "What did management say in the latest results filing about the outlook? Quote the lines and give the source page." | `get_stock_events`, `get_filing_extract` |
| Macro | "Show the latest CPI, WPI, IIP and crude-basket readings and the FBIL USD/INR reference rate." | `get_macro_indicators`, `get_fx_reference_rates` |
| Raw data only | "Show the facts and ratios for this company without any buy or sell view." | any tool: DalalOS returns reported figures and computed ratios only |

Prompt pattern for when recency matters: *"Name the DalalOS tools used, show the source, the cached date and any stale or coverage warning. Do not substitute web search for a missing DalalOS value."* More: [`examples/PROMPTS.md`](examples/PROMPTS.md).

Step-by-step how-tos, each with the tools to use, example prompts, how to check the answer and the limits:

- [FII and DII data in Claude and ChatGPT](docs/guides/fii-dii-flows-in-claude-and-chatgpt.md)
- [Screen Indian stocks in plain English](docs/guides/screen-indian-stocks-in-plain-english.md)
- [Ask AI about earnings calls and filings, with the page behind each answer](docs/guides/earnings-calls-and-filings-with-ai.md)

## What is different

- **Official sources only.** Data comes from NSE and BSE publications, SEBI-mandated BSE-XBRL filings, NSDL, MOSPI, PPAC and FBIL. DalalOS does not use third-party data-vendor feeds.
- **First-party and filing-grounded.** Financials come from SEBI-mandated BSE-XBRL filings; exchange filings are extracted into facts that keep their source page and verbatim quotes.
- **Research only, no brokerage account.** Nothing connects to a broker and nothing places an order. The only write is your own DalalOS watchlist.
- **Source and freshness on every response.** Each result carries its provenance, a `cached_at` time and a `stale` flag. When freshness is the question there is a dedicated `get_data_freshness` tool.
- **Honest gaps.** Missing, not-applicable and stale data are surfaced as such, not replaced with an invented value. A valid zero and missing data are different things.
- **No verdicts.** Raw-as-reported figures or mechanically-computed ratios only: no buy/sell calls, target prices or "top picks".

## DalalOS and NSE's own MCP server

NSE runs its own MCP server for NSE cash-market data: prices, indices and corporate actions. It needs no sign-in, and NSE says its intraday data is delayed by 1 to 3 minutes. If you want NSE intraday prices, use it. DalalOS stock quotes are end-of-day.

DalalOS is for company research on NSE and BSE companies. It adds what NSE's listed tools do not cover:

| | DalalOS | NSE's MCP |
| --- | --- | --- |
| Financial statements and ratios | Yes | Not in its listed tools |
| Shareholding and promoter pledge | Yes | Not in its listed tools |
| Company filings and announcements, with source pages | Yes | Corporate actions only |
| BSE-only companies | Where data exists | NSE cash market |
| Screens, peer comparison, FII/DII and F&O context | Yes | Market movers and index tools |
| Intraday prices | No, end-of-day | Yes, delayed 1 to 3 minutes |
| Sign-in | Yes, free tier | Not needed, per NSE |

You can connect both. DalalOS is not affiliated with NSE. These points come from NSE's MCP page and the DalalOS tool list as checked on 3 November 2026, so check NSE's page for its current tools: https://www.nseindia.com/nse-mcp. Full comparison: https://dalalos.in/compare/nse-mcp-vs-dalalos-mcp.

## Tools

DalalOS exposes **59 current MCP tools**. The live `tools/list` returned 61 entries on 29 October 2026 (server version 1.28.1): those 59, a `ping` helper and one deprecated alias (`get_fii_activity`, use `get_stock_fii_flow`). Directory sites that count every name the server lists, such as Glama, show 61. [`capabilities.json`](capabilities.json) lists 60 (the 59 plus the deprecated alias) and leaves out the `ping` health check. The maintained reference is https://dalalos.in/tools.

| Group | Count | Tools |
| --- | ---: | --- |
| Search and discovery | 9 | `search_stocks`, `screen_stocks`, `screen_by_query`, `list_preset_screens`, `run_preset_screen`, `get_sector_overview`, `list_indices`, `list_index_constituents`, `get_market_heatmap` |
| Quotes and prices | 6 | `get_stock_quote`, `get_batch_quotes`, `get_price_history`, `get_returns`, `get_delivery_trends`, `get_technical_indicators` |
| Financials and ratios | 7 | `get_financials`, `get_financial_trends`, `get_company_profile`, `get_company_report`, `get_company_operating_metrics`, `get_valuation_history`, `get_brsr` |
| Peer comparison | 2 | `get_peer_comparison`, `get_relevant_peers` |
| Ownership and risk | 3 | `get_shareholding`, `get_pledge_trend`, `get_company_exposures` |
| Corporate actions, events and filings | 12 | `get_stock_events`, `get_filing_extract`, `get_filing_extracts`, `get_event_context`, `search_company_disclosures`, `list_announcement_buckets`, `get_announcement_bucket`, `get_corporate_actions`, `get_dividends`, `get_upcoming_results`, `get_market_calendar`, `get_ipos` |
| Market context | 16 | `get_top_movers`, `get_market_breadth`, `get_india_vix`, `get_index_valuation`, `list_index_valuations`, `get_market_fii_dii_flow`, `get_sector_fpi_investment`, `get_sector_fii_flow` (historical), `get_stock_fii_flow` (historical), `get_bulk_block_deals`, `get_derivatives_positioning`, `get_fo_participant_activity`, `get_fno_ban_list`, `get_macro_indicators`, `get_fx_reference_rates`, `get_company_macro_exposures` |
| Watchlist | 3 | `get_watchlist`, `add_to_watchlist`, `remove_from_watchlist` |
| System | 1 | `get_data_freshness` |

Read and write behaviour:

- Market-data tools read a maintained cache; nothing is scraped from an exchange during your tool call.
- Filing tools (`get_stock_events`, `get_filing_extract`, `get_filing_extracts`, `get_announcement_bucket`) can queue filing processing and use a small on-demand allowance, so they are not marked read-only.
- `add_to_watchlist` and `remove_from_watchlist` only change your own DalalOS watchlist. DalalOS is not a broker and cannot place orders.

## Data sources

| Source | Used for |
| --- | --- |
| NSE archives | End-of-day prices and traded-market fields, index and exchange-published datasets |
| BSE official interfaces and filings | Security master, corporate announcements, filings, corporate actions |
| SEBI-mandated BSE-XBRL filings | Reported financial statements and the ratios computed from them |
| NSDL fortnightly sector-wise FPI report | Sector-level foreign portfolio investment |
| MOSPI, PPAC, FBIL | Macro indicators, crude basket and USD/INR reference rates |

Quote-style data is end-of-day, not live ticks. Freshness differs by domain: prices refresh after an exchange session is published, filings arrive when the exchange publishes them, ownership follows its reporting cadence. Details: [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md) and https://dalalos.in/docs/data-sources-and-freshness.

### Response envelope

Tool responses share one envelope: `status`, `data`, `source`, `cached_at`, `stale`, plus `error` and a `reason_code` when something is unavailable, not applicable or incomplete. Surface `source` and `cached_at` when you quote a figure.

## Pricing

Free to start with a monthly credit allowance, no card and no waitlist. Every plan, including the free one, includes REST API access with its own monthly REST credits; paid plans add higher limits. Current allowances and prices: https://dalalos.in/pricing.

## Boundaries

- **Not real-time:** quote-style data is end-of-day, not a tick or order-book feed.
- **Research, not execution:** not a broker; no orders or trades.
- **No investment advice:** no buy/sell calls, target prices or recommendations.
- **Account writes are limited** to your own DalalOS watchlist.
- **Not affiliated** with or endorsed by NSE, BSE, SEBI, Anthropic, OpenAI, Cursor or any other client or data vendor.

## About this repository

This is the public project, integration and discovery surface for DalalOS. It holds connection documentation, the registry manifest, the sanitized capability list, example prompts and the source of the `dalalos` Python REST client. It intentionally does not contain the DalalOS backend: no ingestion code, schemas, deployment details or credentials.

| File | Purpose |
| --- | --- |
| [`server.json`](server.json) | Official MCP Registry manifest (`in.dalalos/mcp`) |
| [`capabilities.json`](capabilities.json) | Public tool names with read/write and deprecation flags |
| [`glama.json`](glama.json), [`smithery.yaml`](smithery.yaml) | Directory metadata for Glama and Smithery |
| [`docs/CONNECT.md`](docs/CONNECT.md) | Connection and authentication notes |
| [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md) | Provenance and freshness contract |
| [`docs/guides/`](docs/guides) | How-tos: FII/DII flows, plain-English screens, earnings calls and filings |
| [`docs/DIRECTORY_LISTING.md`](docs/DIRECTORY_LISTING.md) | Canonical copy for MCP directories and catalogs |
| [`docs/OPENAI_PLUGIN_SUBMISSION.md`](docs/OPENAI_PLUGIN_SUBMISSION.md) | OpenAI Plugin listing and review notes |
| [`examples/PROMPTS.md`](examples/PROMPTS.md) | Example research prompts and out-of-scope requests |
| [`python/`](python) | Source of the `dalalos` Python client for the REST API (PyPI: [`dalalos`](https://pypi.org/project/dalalos/)) |
| [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md) | Contribution guardrails and security reporting |

Privacy: https://dalalos.in/privacy. Terms: https://dalalos.in/terms. Questions: https://dalalos.in/contact.

The documentation and metadata in this repository are MIT licensed ([`LICENSE`](LICENSE)). The hosted service and the data it returns are governed by the DalalOS terms, not by that licence; see [`NOTICE`](NOTICE).
