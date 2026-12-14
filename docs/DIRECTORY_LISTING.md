# DalalOS directory listing kit

Use this page when adding or updating DalalOS in an MCP directory, AI-tool catalog, developer resource list or finance-data roundup. The prose is deliberately capability-stable: it does not hard-code a tool count that can drift as the hosted service evolves.

## Canonical identity

- **Name:** DalalOS
- **Category:** Indian stock-market data / financial research / MCP server
- **Website:** https://dalalos.in
- **Public GitHub project:** https://github.com/BeyondNoww/DalalOS-Indian-Stock-Research
- **Hosted MCP endpoint:** `https://mcp.dalalos.in/mcp`
- **Official MCP Registry name:** `in.dalalos/mcp` (domain-verified; supersedes the older `io.github.aatharva16/dalalos` entry)
- **Machine-readable capabilities:** https://github.com/BeyondNoww/DalalOS-Indian-Stock-Research/blob/main/capabilities.json
- **Connection guide:** https://dalalos.in/connect
- **Tool reference:** https://dalalos.in/tools
- **Data sources & freshness:** https://dalalos.in/docs/data-sources-and-freshness

## Directory links

Use the matching link for the website or setup field. Keep the hosted MCP endpoint unchanged.

| Directory | Setup link |
| --- | --- |
| github | https://dalalos.in/connect?utm_source=github&utm_medium=referral&utm_campaign=mcp_directory |
| mcp_registry | https://dalalos.in/connect?utm_source=mcp_registry&utm_medium=referral&utm_campaign=mcp_directory |
| glama | https://dalalos.in/connect?utm_source=glama&utm_medium=referral&utm_campaign=mcp_directory |
| mcp_so | https://dalalos.in/connect?utm_source=mcp_so&utm_medium=referral&utm_campaign=mcp_directory |

List authentication as OAuth. Clients that require a bearer token can use a DalalOS API key.

## One-line description

> Hosted MCP server for filing-grounded Indian NSE/BSE stock research: sourced facts and mechanically-computed ratios, with source and freshness on every response.

## Short description

> DalalOS connects MCP-compatible AI clients to sourced Indian NSE/BSE research data, including end-of-day prices, financials and mechanically-computed ratios, ownership, disclosures, corporate actions, screening, indices and market context. Market-data tools read a maintained cache; filing tools can queue on-demand processing, and the caller's account-scoped DalalOS watchlist is the only account write. DalalOS is not a broker, live tick feed or investment-advice service.

## Capability counts

When a directory requires an exact current tool count, read it from [`../capabilities.json`](../capabilities.json) rather than copying a number from prose:

- use `preferred_tool_count` for the current non-deprecated capability count;
- use `registered_tool_count` only when the directory explicitly wants every registered MCP name, including compatibility aliases (it excludes the `ping` health check, so a directory that scans the live `tools/list` may show one more);
- do not count deprecated aliases as separate preferred product capabilities;
- use the per-tool `read_only` / `destructive` flags to preserve the market-data-read versus account-watchlist-write distinction.

## Suggested tags

`mcp`, `model-context-protocol`, `finance`, `financial-data`, `stock-market`, `india`, `nse`, `bse`, `market-data`, `ai-agents`, `stock-research`, `streamable-http`, `filings`, `fii-dii`, `remote-mcp`

## Pricing

Free to start with no card; paid plans are on https://dalalos.in/pricing. Quote the live pricing page rather than a number copied here.

## Authentication

- OAuth (browser sign-in) for Claude, ChatGPT, Cursor, VS Code and other clients that support it.
- Fallback for compatible clients that require it: DalalOS API key via Bearer authentication.
- Never include a real API key or credential in a public directory listing.

## Data/freshness wording

Use these statements when a directory asks about data quality or latency:

- Quote-style stock-market data is end-of-day, not real-time tick/order-book data.
- DalalOS uses official and public Indian-market sources appropriate to each supported data domain.
- Results expose source/freshness or coverage context where applicable; unavailable data should not be represented as an invented value.
- Financial and market outputs are reported facts or mechanically-computed measures, not buy/sell recommendations or target prices.

## Example prompts

- “Show the latest available end-of-day quote for RELIANCE with its source and freshness date.”
- “Compare HDFC Bank with relevant peers using sourced valuation and operating metrics.”
- “Show the latest shareholding pattern and promoter-pledge trend for this company.”
- “Screen Indian IT stocks using the raw filters I specify; do not turn the results into investment recommendations.”

More examples: [`../examples/PROMPTS.md`](../examples/PROMPTS.md).

## Do not use stale claims

Do not copy an old hard-coded tool count, claim real-time prices, describe DalalOS as a trading/execution service, or imply that it issues investment recommendations. When an external listing disagrees with this page or the maintained website, use the current public DalalOS documentation and `capabilities.json` as the public discovery references and update the external listing.
