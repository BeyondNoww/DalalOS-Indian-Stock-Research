"""Live smoke test against the real API. Skipped unless DALALOS_API_KEY is set.

Each test makes one or two small calls (about 30 credits for the whole file).
Run with:  DALALOS_API_KEY=... pytest tests/test_live.py -v
"""

import itertools
import os
from datetime import datetime, timedelta, timezone

import pytest

import dalalos
from dalalos import Client

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(not os.environ.get("DALALOS_API_KEY"), reason="DALALOS_API_KEY not set"),
]


@pytest.fixture(scope="module")
def c():
    with Client() as client:
        yield client


def ok(r):
    assert r["status"] == "success", r.get("error")
    assert "source" in r and "stale" in r
    return r["data"]


def test_search_and_resolve(c):
    rows = ok(c.search("tata consultancy", limit=3))
    assert any(row["nse_symbol"] == "TCS" for row in rows)
    match = c.resolve("TCS")
    assert match["isin"] == "INE467B01029" and match["bse_code"] == "532540"


def test_quote(c):
    r = c.quote("TCS")
    data = ok(r)
    assert data["nse_symbol"] == "TCS" and data["price"] > 0
    assert r["as_of"]


def test_quote_bse_only_company_by_bse_code(c):
    data = ok(c.quote("543895"))
    assert data["isin"] and not data.get("nse_symbol")


def test_quotes(c):
    data = ok(c.quotes(["TCS", "INFY"]))
    assert {row["query"] for row in data} == {"TCS", "INFY"}


def test_profile(c):
    assert "identity" in ok(c.profile("INFY"))


def test_financials_annual_range(c):
    r = c.financials("TCS", period_type="annual", from_fy=2024, to_fy=2026)
    data = ok(r)
    labels = [p["fiscal_label"] for p in data["periods"]]
    assert "FY26" in labels and data["periods"][0]["source_document_url"]
    assert r["meta"]["credits_charged"] >= 1


def test_financials_quarterly(c):
    data = ok(c.quarterly_financials("INFY", limit=2))
    assert data["period_type"] == "quarterly" and len(data["periods"]) == 2


def test_financial_versions(c):
    assert "versions" in ok(c.financial_versions("TCS", period_type="annual", limit=2))


def test_financial_changes_and_iterator(c):
    since = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    assert "changes" in ok(c.financial_changes(since=since, limit=2))
    rows = list(itertools.islice(c.iter_financial_changes(since=since, limit=2), 3))
    assert len(rows) == 3 and len({r["version_id"] for r in rows}) == 3


def test_ratios(c):
    assert len(ok(c.ratios())["metrics"]) > 10


def test_screen(c):
    data = ok(c.screen(sector="Information Technology", roe_min=0.25, limit=3))
    assert data["results"] and all(row["sector"] == "Information Technology" for row in data["results"])


def test_screen_query(c):
    data = ok(c.screen_query("Return on capital employed > 22% AND Market Capitalization > 500", limit=3))
    assert len(data["results"]) == 3 and data["pagination"]["snapshot_id"]


def test_shareholding(c):
    data = ok(c.shareholding("TCS", limit=2))
    assert data["periods"][0]["promoter_pct"] > 0 and data["periods"][0]["source_url"]


def test_pledge_trend(c):
    assert ok(c.pledge_trend("TCS", limit=2))["periods"]


def test_events_and_iterator(c):
    assert "events" in ok(c.events("RELIANCE", days=30, limit=3))
    rows = list(itertools.islice(c.iter_events("RELIANCE", days=60, limit=3), 5))
    assert len(rows) == 5 and len({r["news_id"] for r in rows}) == 5


def test_documents_and_iterator(c):
    data = ok(c.documents("RELIANCE", document_type="annual_report", limit=2))
    assert all(d["source_url"] for d in data["documents"])
    rows = list(itertools.islice(c.iter_documents("RELIANCE", days=120, limit=2), 3))
    assert len(rows) == 3


def test_corporate_actions(c):
    actions = ok(c.corporate_actions("TCS", years=3))["actions"]
    assert actions and "ex_date" in actions[0]


def test_dividends(c):
    assert "dividends" in ok(c.dividends("TCS", years=2))


def test_insider_trades(c):
    data = ok(c.insider_trades(days=30, limit=3))
    assert "results" in data and data["from_date"]


def test_bulk_block_deals_and_iterator(c):
    assert "deals" in ok(c.bulk_block_deals("RELIANCE", exchange="all", days=1825, limit=2))
    rows = list(itertools.islice(c.iter_bulk_block_deals("RELIANCE", exchange="all", days=1825, limit=2), 3))
    assert len(rows) == 3


def test_fii_dii(c):
    rows = ok(c.fii_dii(from_="2026-11-24", to="2026-12-05"))["results"]
    assert rows and {"fii_net", "dii_net", "trade_date"} <= set(rows[0])


def test_price_history_and_frame(c):
    r = c.price_history("TCS", days=10)
    assert ok(r)["bars"]
    pd = pytest.importorskip("pandas")
    df = r.to_frame()
    assert isinstance(df, pd.DataFrame) and "close" in df.columns


def test_long_daily_window_comes_back_weekly(c):
    data = ok(c.price_history("TCS", days=1825))
    assert data["interval"] == "weekly" and data["count"] <= 750


def test_freshness(c):
    assert ok(c.freshness())


def test_not_found(c):
    with pytest.raises(dalalos.NotFoundError):
        c.quote("ZZZNOTACOMPANY")


def test_bad_key():
    with Client(api_key="not-a-real-key") as bad:
        with pytest.raises(dalalos.AuthenticationError) as info:
            bad.quote("TCS")
    assert info.value.status == 401
