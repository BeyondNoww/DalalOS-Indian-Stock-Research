"""Unit tests with a fake requests session; no network."""

import json

import pytest

import dalalos
from dalalos import Client
from dalalos.errors import (
    AuthenticationError,
    BadRequestError,
    ConflictError,
    DalalOSError,
    NotFoundError,
    PermissionDeniedError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
)

BASE = "https://mcp.dalalos.in/v1"


class FakeResponse:
    def __init__(self, status_code=200, body=None, headers=None, text=None):
        self.status_code = status_code
        self._body = body
        self.headers = headers or {}
        self.text = text if text is not None else (json.dumps(body) if body is not None else "")
        self.reason = "reason"

    def json(self):
        if self._body is None:
            raise ValueError("no json")
        return self._body


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []
        self.headers = {}

    def request(self, method, url, params=None, json=None, timeout=None):
        self.calls.append({"method": method, "url": url, "params": params, "json": json})
        if not self.responses:
            raise AssertionError("unexpected request")
        return self.responses.pop(0)

    def close(self):
        pass


def ok(data, **extra):
    body = {"status": "success", "data": data, "source": "cache", "cached_at": "2026-12-05T00:00:00+00:00",
            "stale": False, "error": None, "reason_code": None}
    body.update(extra)
    return FakeResponse(200, body)


def make(*responses, **kwargs):
    session = FakeSession(responses)
    return Client(api_key="test-key", session=session, **kwargs), session


def test_requires_key(monkeypatch):
    monkeypatch.delenv("DALALOS_API_KEY", raising=False)
    with pytest.raises(DalalOSError, match="dashboard/keys"):
        Client()


def test_reads_env_key(monkeypatch):
    monkeypatch.setenv("DALALOS_API_KEY", "env-key")
    c = Client(session=FakeSession([]))
    assert c.session.headers["Authorization"] == "Bearer env-key"
    assert c.session.headers["User-Agent"] == f"dalalos-python/{dalalos.__version__}"


def test_body_returned_untouched():
    c, s = make(ok({"price": 1382.6}, as_of="2026-12-05", data_age_seconds=12.5))
    r = c.quote("RELIANCE")
    assert s.calls[0]["url"] == f"{BASE}/stocks/RELIANCE/quote"
    assert r["data"]["price"] == 1382.6
    assert r["source"] == "cache" and r["as_of"] == "2026-12-05" and r["data_age_seconds"] == 12.5
    assert isinstance(r, dict) and json.loads(json.dumps(r)) == dict(r)


ROUTES = [
    (lambda c: c.search("reliance", limit=5), "GET", "/search", {"q": "reliance", "limit": 5}),
    (lambda c: c.profile("TCS"), "GET", "/stocks/TCS/profile", {}),
    (lambda c: c.quotes(["TCS", "INFY"]), "GET", "/quotes", {"symbols": "TCS,INFY"}),
    (lambda c: c.price_history("TCS", days=30, adjusted=True, interval="daily"), "GET",
     "/stocks/TCS/price-history", {"days": 30, "adjusted": "true", "interval": "daily"}),
    (lambda c: c.financials("TCS", period_type="annual", from_fy=2022, to_fy=2026), "GET",
     "/stocks/TCS/financials", {"period_type": "annual", "from_fy": 2022, "to_fy": 2026}),
    (lambda c: c.annual_financials("TCS", limit=3), "GET", "/stocks/TCS/financials",
     {"period_type": "annual", "limit": 3}),
    (lambda c: c.quarterly_financials("TCS", from_="2025-01-01", to="2025-12-31"), "GET",
     "/stocks/TCS/financials", {"period_type": "quarterly", "from": "2025-01-01", "to": "2025-12-31"}),
    (lambda c: c.financial_versions("TCS", period_type="annual", limit=5), "GET",
     "/stocks/TCS/financials/versions", {"period_type": "annual", "limit": 5}),
    (lambda c: c.financial_changes(since="2026-12-01T00:00:00Z", limit=10), "GET",
     "/changes/financials", {"since": "2026-12-01T00:00:00Z", "limit": 10}),
    (lambda c: c.ratios(), "GET", "/ratios", {}),
    (lambda c: c.screen(sector="Information Technology", pe_max=30, limit=5), "GET", "/screen",
     {"sector": "Information Technology", "pe_max": 30, "limit": 5}),
    (lambda c: c.shareholding("TCS", limit=4), "GET", "/stocks/TCS/shareholding", {"limit": 4}),
    (lambda c: c.pledge_trend("TCS", limit=4), "GET", "/stocks/TCS/pledge-trend", {"limit": 4}),
    (lambda c: c.events("TCS", days=30), "GET", "/stocks/TCS/events", {"days": 30}),
    (lambda c: c.announcements("TCS", days=7), "GET", "/stocks/TCS/events", {"days": 7}),
    (lambda c: c.documents("TCS", document_type="annual_report", limit=5), "GET",
     "/stocks/TCS/documents", {"document_type": "annual_report", "limit": 5}),
    (lambda c: c.corporate_actions("TCS", years=5, types=["split", "bonus"]), "GET",
     "/stocks/TCS/corporate-actions", {"years": 5, "types": "split,bonus"}),
    (lambda c: c.dividends("TCS", years=3), "GET", "/stocks/TCS/dividends", {"years": 3}),
    (lambda c: c.insider_trades(symbol="TCS", days=90, side="all", include_derivatives=False), "GET",
     "/insider-trades", {"symbol": "TCS", "days": 90, "side": "all", "include_derivatives": "false"}),
    (lambda c: c.bulk_block_deals("RELIANCE", exchange="all", days=365), "GET",
     "/stocks/RELIANCE/bulk-block-deals", {"exchange": "all", "days": 365}),
    (lambda c: c.fii_dii(from_="2026-11-01", to="2026-11-30"), "GET", "/market-fii-dii-flow",
     {"from": "2026-11-01", "to": "2026-11-30"}),
    (lambda c: c.freshness(), "GET", "/freshness", {}),
    (lambda c: c.get("/indices"), "GET", "/indices", {}),
]


@pytest.mark.parametrize("call,method,path,params", ROUTES)
def test_route_mapping(call, method, path, params):
    c, s = make(ok({}))
    call(c)
    assert s.calls[0]["method"] == method
    assert s.calls[0]["url"] == BASE + path
    assert s.calls[0]["params"] == params


def test_screen_query_posts_json():
    c, s = make(ok({"results": []}))
    c.screen_query("Return on capital employed > 22%", limit=10, include_condition_counts=True)
    call = s.calls[0]
    assert call["method"] == "POST" and call["url"] == f"{BASE}/screen/query"
    assert call["json"] == {"query": "Return on capital employed > 22%", "limit": 10,
                            "include_condition_counts": True}


def test_symbol_is_url_encoded():
    c, s = make(ok({}))
    c.quote("M&M")
    assert s.calls[0]["url"] == f"{BASE}/stocks/M%26M/quote"


def test_resolve_returns_first_match():
    c, _ = make(ok([{"isin": "INE467B01029", "nse_symbol": "TCS", "bse_code": "532540"}]))
    assert c.resolve("tata consultancy")["bse_code"] == "532540"
    c, _ = make(ok([]))
    assert c.resolve("nothing") is None


@pytest.mark.parametrize("status,cls", [
    (400, BadRequestError), (401, AuthenticationError), (402, QuotaExceededError),
    (403, PermissionDeniedError), (404, NotFoundError), (409, ConflictError), (503, ServerError),
])
def test_typed_errors(status, cls):
    body = {"status": "error", "error": f"message {status}", "reason_code": "code"}
    c, _ = make(FakeResponse(status, body), max_retries=0)
    with pytest.raises(cls) as info:
        c.quote("X")
    assert info.value.status == status
    assert info.value.reason_code == "code"
    assert info.value.message == f"message {status}"
    assert str(info.value) == f"{status} code: message {status}"


def test_quota_error_fields():
    body = {"status": "error", "error": "quota", "reason_code": "quota_exceeded",
            "credits_needed": 4, "credits_remaining": 1}
    c, _ = make(FakeResponse(402, body))
    with pytest.raises(QuotaExceededError) as info:
        c.financials("TCS", from_fy=2017, to_fy=2026)
    assert info.value.credits_needed == 4 and info.value.credits_remaining == 1


def test_non_json_error():
    c, _ = make(FakeResponse(502, None, text="Bad gateway"))
    with pytest.raises(ServerError, match="Bad gateway"):
        c.quote("X")


def test_429_retries_after_retry_after(monkeypatch):
    slept = []
    monkeypatch.setattr("dalalos.client.time.sleep", lambda s: slept.append(s))
    limited = FakeResponse(429, {"status": "error", "error": "slow down", "reason_code": "rate_limited"},
                           headers={"Retry-After": "2"})
    c, s = make(limited, ok({"price": 1}))
    assert c.quote("TCS")["data"]["price"] == 1
    assert slept == [2.0] and len(s.calls) == 2


def test_429_raises_with_retry_after_when_retries_spent(monkeypatch):
    monkeypatch.setattr("dalalos.client.time.sleep", lambda s: None)
    limited = FakeResponse(429, {"status": "error", "error": "slow down", "reason_code": "rate_limited"},
                           headers={"Retry-After": "7"})
    c, s = make(limited, limited, max_retries=1)
    with pytest.raises(RateLimitError) as info:
        c.quote("TCS")
    assert info.value.retry_after == 7.0 and len(s.calls) == 2


def test_429_long_wait_is_not_slept(monkeypatch):
    monkeypatch.setattr("dalalos.client.time.sleep", lambda s: pytest.fail("slept"))
    limited = FakeResponse(429, {"status": "error", "error": "x", "reason_code": "rate_limited"},
                           headers={"Retry-After": "600"})
    c, _ = make(limited)
    with pytest.raises(RateLimitError):
        c.quote("TCS")


def test_iter_events_follows_meta_cursor():
    c, s = make(
        ok({"events": [{"news_id": "a"}, {"news_id": "b"}]}, meta={"next_cursor": "c1"}),
        ok({"events": [{"news_id": "c"}]}, meta={"next_cursor": None}),
    )
    ids = [e["news_id"] for e in c.iter_events("TCS", from_="2024-01-01", to="2026-11-30", limit=2)]
    assert ids == ["a", "b", "c"]
    assert s.calls[0]["params"] == {"from": "2024-01-01", "to": "2026-11-30", "limit": 2}
    assert s.calls[1]["params"]["cursor"] == "c1"


def test_iter_bulk_deals_follows_data_cursor_and_has_more():
    c, s = make(
        ok({"deals": [{"deal_date": "2026-10-08"}], "has_more": True, "next_cursor": "x"}),
        ok({"deals": [{"deal_date": "2026-09-01"}], "has_more": False, "next_cursor": None}),
    )
    rows = list(c.iter_bulk_block_deals("RELIANCE", exchange="all", from_date="2022-01-01"))
    assert [r["deal_date"] for r in rows] == ["2026-10-08", "2026-09-01"]
    assert s.calls[1]["params"]["cursor"] == "x"


def test_iter_stops_on_repeated_cursor():
    page = ok({"documents": [{"news_id": "a"}]}, meta={"next_cursor": "same"})
    c, s = make(page, page, page)
    assert len(list(c.iter_documents("TCS", days=30))) == 2
    assert len(s.calls) == 2


def test_iter_financial_changes():
    c, s = make(
        ok({"changes": [{"version_id": 1}], "has_more": True, "next_since": "t1", "next_after_id": 1}),
        ok({"changes": [{"version_id": 2}], "has_more": False, "next_since": "t2", "next_after_id": 2}),
    )
    assert [r["version_id"] for r in c.iter_financial_changes(since="t0")] == [1, 2]
    assert s.calls[1]["params"] == {"since": "t1", "after_id": 1}


def test_credits_charged_header():
    resp = ok({})
    resp.headers = {"X-DalalOS-Credits-Charged": "3"}
    c, _ = make(resp)
    assert c.quote("TCS").credits_charged == 3


def test_rows_and_to_frame():
    pd = pytest.importorskip("pandas")
    c, _ = make(ok({"isin": "X", "bars": [{"date": "2026-12-01", "close": 1.0}, {"date": "2026-12-02", "close": 2.0}]}))
    r = c.price_history("TCS")
    assert len(r.rows()) == 2
    df = r.to_frame()
    assert isinstance(df, pd.DataFrame) and list(df["close"]) == [1.0, 2.0]

    c, _ = make(ok({"periods": [{"period_end": "2026-03-31", "income": {"revenue": 10}}]}))
    df = c.financials("TCS").to_frame()
    assert df.loc[0, "income.revenue"] == 10

    c, _ = make(ok([{"nse_symbol": "TCS"}]))
    assert list(dalalos.to_frame(c.search("tcs"))["nse_symbol"]) == ["TCS"]
