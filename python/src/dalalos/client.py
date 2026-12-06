"""HTTP client for the DalalOS REST API (https://mcp.dalalos.in/v1).

Each method maps to one REST route and takes that route's own parameter
names. Python reserves ``from``, so date ranges take ``from_`` and send it as
``from``. Every method returns a :class:`~dalalos.response.Response`: the
JSON body as the API sent it.
"""

import os
import time
from typing import Any, Dict, Iterator, List, Mapping, Optional, Sequence, Union

import requests

from ._version import __version__
from .errors import DalalOSError, RateLimitError, error_for_status, parse_retry_after
from .response import Response, extract_rows

DEFAULT_BASE_URL = "https://mcp.dalalos.in/v1"
KEYS_URL = "https://dalalos.in/dashboard/keys"

Symbols = Union[str, Sequence[str]]


class Client:
    """DalalOS REST client.

    >>> from dalalos import Client
    >>> c = Client()                      # reads DALALOS_API_KEY
    >>> c.quote("RELIANCE")["data"]["price"]

    ``q`` arguments accept an NSE symbol, an ISIN or a BSE code. Use the ISIN
    or BSE code for BSE-only companies, whose ``nse_symbol`` is empty.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: float = 30.0,
        max_retries: int = 2,
        max_retry_wait: float = 60.0,
        session: Optional[requests.Session] = None,
    ) -> None:
        key = api_key if api_key is not None else os.environ.get("DALALOS_API_KEY")
        if not key:
            raise DalalOSError(
                f"No API key. Pass api_key= or set DALALOS_API_KEY. Create a free key at {KEYS_URL}"
            )
        self.base_url = (base_url or os.environ.get("DALALOS_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.max_retries = max(0, int(max_retries))
        self.max_retry_wait = max_retry_wait
        self.session = session if session is not None else requests.Session()
        self.session.headers["Authorization"] = f"Bearer {key}"
        self.session.headers.setdefault("Accept", "application/json")
        self.session.headers["User-Agent"] = f"dalalos-python/{__version__}"

    def __repr__(self) -> str:
        return f"Client(base_url={self.base_url!r})"

    def close(self) -> None:
        self.session.close()

    def __enter__(self) -> "Client":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    # ------------------------------------------------------------------ core

    def get(self, path: str, **params: Any) -> Response:
        """GET any /v1 route. Use for routes without a named method."""
        return self._request("GET", path, params=params)

    def post(self, path: str, body: Optional[Mapping[str, Any]] = None) -> Response:
        """POST JSON to any /v1 route."""
        return self._request("POST", path, json_body=dict(body or {}))

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Mapping[str, Any]] = None,
        json_body: Optional[Mapping[str, Any]] = None,
    ) -> Response:
        url = self.base_url + "/" + path.lstrip("/")
        query = _clean_params(params or {})
        attempt = 0
        while True:
            resp = self.session.request(method, url, params=query, json=json_body, timeout=self.timeout)
            if resp.status_code == 429 and attempt < self.max_retries:
                wait = parse_retry_after(resp.headers.get("Retry-After"))
                wait = 1.0 if wait is None else wait
                if wait <= self.max_retry_wait:
                    attempt += 1
                    time.sleep(wait)
                    continue
            return self._handle(resp)

    @staticmethod
    def _handle(resp: requests.Response) -> Response:
        try:
            body = resp.json()
        except ValueError:
            body = None
        headers = dict(resp.headers)
        if resp.status_code >= 400:
            message = None
            reason = None
            if isinstance(body, dict):
                message = body.get("error") or body.get("message") or body.get("detail")
                reason = body.get("reason_code")
            if not isinstance(message, str):
                message = (resp.text or resp.reason or "request failed").strip()[:500]
            cls = error_for_status(resp.status_code)
            raise cls(message, status=resp.status_code, reason_code=reason,
                      body=body if isinstance(body, dict) else None, headers=headers)
        if not isinstance(body, dict):
            raise DalalOSError("Response was not a JSON object", status=resp.status_code, headers=headers)
        return Response(body, headers=headers, status_code=resp.status_code)

    def _paginate(self, path: str, params: Dict[str, Any], row_key: str) -> Iterator[Dict[str, Any]]:
        params = dict(params)
        seen = set()
        while True:
            page = self.get(path, **params)
            data = page.get("data")
            rows = data.get(row_key) if isinstance(data, dict) else None
            for row in rows or []:
                yield row
            cursor = _lookup(page, "next_cursor")
            has_more = _lookup(page, "has_more")
            if not cursor or has_more is False or cursor in seen:
                return
            seen.add(cursor)
            params["cursor"] = cursor

    # ------------------------------------------------------------ discovery

    def search(self, q: str, limit: Optional[int] = None) -> Response:
        """``GET /search``: securities by name, NSE symbol, BSE code or ISIN."""
        return self.get("/search", q=q, limit=limit)

    def resolve(self, q: str) -> Optional[Dict[str, Any]]:
        """First match from ``/search`` as one dict (isin, nse_symbol, bse_code, name, ...), or None."""
        rows = extract_rows(self.search(q, limit=1).get("data"))
        return rows[0] if rows else None

    def profile(self, q: str) -> Response:
        """``GET /stocks/{q}/profile``: company profile."""
        return self.get(f"/stocks/{_seg(q)}/profile")

    # --------------------------------------------------------------- prices

    def quote(self, q: str) -> Response:
        """``GET /stocks/{q}/quote``: latest end-of-day quote."""
        return self.get(f"/stocks/{_seg(q)}/quote")

    def quotes(self, symbols: Symbols) -> Response:
        """``GET /quotes``: end-of-day quotes for up to 20 symbols."""
        return self.get("/quotes", symbols=_join(symbols))

    def price_history(
        self,
        q: str,
        days: Optional[int] = None,
        adjusted: Optional[bool] = None,
        interval: Optional[str] = None,
    ) -> Response:
        """``GET /stocks/{q}/price-history``: OHLCV bars.

        ``days`` 1..1825, ``interval`` daily | weekly | monthly. At most 750
        bars come back; a longer daily window is returned as weekly bars.
        """
        return self.get(f"/stocks/{_seg(q)}/price-history", days=days, adjusted=adjusted, interval=interval)

    # ----------------------------------------------------------- financials

    def financials(
        self,
        q: str,
        period_type: Optional[str] = None,
        limit: Optional[int] = None,
        from_fy: Optional[int] = None,
        to_fy: Optional[int] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        statement_type: Optional[str] = None,
        **params: Any,
    ) -> Response:
        """``GET /stocks/{q}/financials``: P&L, balance sheet, TTM and margins.

        ``period_type`` quarterly (default) | annual | half_yearly.
        ``from_fy``/``to_fy`` are Indian fiscal years ending March (2024 is
        FY2023-24), at most a 10-year span. How far back data goes depends on
        the company. ``statement_type`` auto | consolidated | standalone.
        """
        return self.get(
            f"/stocks/{_seg(q)}/financials",
            period_type=period_type, limit=limit, from_fy=from_fy, to_fy=to_fy,
            **{"from": from_, "to": to}, statement_type=statement_type, **params,
        )

    def annual_financials(self, q: str, **kwargs: Any) -> Response:
        """``financials`` with ``period_type="annual"``."""
        return self.financials(q, period_type="annual", **kwargs)

    def quarterly_financials(self, q: str, **kwargs: Any) -> Response:
        """``financials`` with ``period_type="quarterly"``."""
        return self.financials(q, period_type="quarterly", **kwargs)

    def financial_versions(
        self,
        q: str,
        period_type: Optional[str] = None,
        limit: Optional[int] = None,
        statement_type: Optional[str] = None,
        period_end: Optional[str] = None,
    ) -> Response:
        """``GET /stocks/{q}/financials/versions``: every stored version of a filing."""
        return self.get(
            f"/stocks/{_seg(q)}/financials/versions",
            period_type=period_type, limit=limit, statement_type=statement_type, period_end=period_end,
        )

    def financial_changes(
        self,
        since: Optional[str] = None,
        limit: Optional[int] = None,
        revision_kind: Optional[str] = None,
        after_id: Optional[int] = None,
    ) -> Response:
        """``GET /changes/financials``: filings stored since ``since`` (UTC ISO, at most 30 days back)."""
        return self.get("/changes/financials", since=since, limit=limit,
                        revision_kind=revision_kind, after_id=after_id)

    def iter_financial_changes(
        self,
        since: Optional[str] = None,
        limit: Optional[int] = None,
        revision_kind: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Yield every change, following ``next_since``/``next_after_id`` while ``has_more``."""
        after_id: Optional[int] = None
        seen = set()
        while True:
            page = self.financial_changes(since=since, limit=limit, revision_kind=revision_kind, after_id=after_id)
            data = page.get("data") or {}
            for row in data.get("changes") or []:
                yield row
            if not data.get("has_more"):
                return
            marker = (data.get("next_since"), data.get("next_after_id"))
            if marker in seen or marker == (None, None):
                return
            seen.add(marker)
            since, after_id = marker

    # -------------------------------------------------------------- screens

    def ratios(self) -> Response:
        """``GET /ratios``: the metric registry (ids, labels, units, filterable, sortable)."""
        return self.get("/ratios")

    def screen(
        self,
        sort_by: Optional[str] = None,
        order: Optional[str] = None,
        limit: Optional[int] = None,
        **filters: Any,
    ) -> Response:
        """``GET /screen``: filter the universe.

        Any other keyword is a filter, for example ``pe_max=20``,
        ``roe_min=0.15`` (fractions, not percentages) or
        ``sector="Information Technology"``. An unknown key returns a 400
        listing every accepted key. ``limit`` 1..100.
        """
        return self.get("/screen", sort_by=sort_by, order=order, limit=limit, **filters)

    def screen_query(
        self,
        query: str,
        dialect: Optional[str] = None,
        sort_by: Optional[str] = None,
        order: Optional[str] = None,
        limit: Optional[int] = None,
        snapshot_id: Optional[str] = None,
        **body: Any,
    ) -> Response:
        """``POST /screen/query``: a Screener.in-style expression.

        Example: ``"Return on capital employed > 22% AND Market Capitalization > 500"``.
        ``dialect`` screener (default) | dalalos. Pass the returned
        ``snapshot_id`` to read the next page of the same generation.
        """
        payload = _clean_params({
            "query": query, "dialect": dialect, "sort_by": sort_by, "order": order,
            "limit": limit, "snapshot_id": snapshot_id, **body,
        }, stringify=False)
        return self.post("/screen/query", payload)

    # ------------------------------------------------------------ ownership

    def shareholding(
        self,
        q: str,
        limit: Optional[int] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        from_fy: Optional[int] = None,
        to_fy: Optional[int] = None,
    ) -> Response:
        """``GET /stocks/{q}/shareholding``: promoter / FII / DII / public by quarter."""
        return self.get(f"/stocks/{_seg(q)}/shareholding", limit=limit,
                        **{"from": from_, "to": to}, from_fy=from_fy, to_fy=to_fy)

    def pledge_trend(self, q: str, limit: Optional[int] = None) -> Response:
        """``GET /stocks/{q}/pledge-trend``: promoter pledge by quarter."""
        return self.get(f"/stocks/{_seg(q)}/pledge-trend", limit=limit)

    def insider_trades(
        self,
        symbol: Optional[str] = None,
        days: Optional[int] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        category: Optional[str] = None,
        side: Optional[str] = None,
        min_value_inr: Optional[float] = None,
        include_derivatives: Optional[bool] = None,
        group_by: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> Response:
        """``GET /insider-trades``: SEBI PIT disclosures, market-wide or for one company.

        ``category`` promoters (default) | directors_kmp | designated | relatives | all.
        ``side`` trades (default) | buy | sell | pledge | all.
        """
        return self.get(
            "/insider-trades", symbol=symbol, days=days, **{"from": from_, "to": to},
            category=category, side=side, min_value_inr=min_value_inr,
            include_derivatives=include_derivatives, group_by=group_by, limit=limit,
        )

    def bulk_block_deals(
        self,
        q: str,
        deal_type: Optional[str] = None,
        exchange: Optional[str] = None,
        days: Optional[int] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> Response:
        """``GET /stocks/{q}/bulk-block-deals``. ``exchange`` nse (default) | bse | all."""
        return self.get(
            f"/stocks/{_seg(q)}/bulk-block-deals", deal_type=deal_type, exchange=exchange, days=days,
            from_date=from_date, to_date=to_date, cursor=cursor, limit=limit,
        )

    def iter_bulk_block_deals(self, q: str, **kwargs: Any) -> Iterator[Dict[str, Any]]:
        """Yield every deal in the window, following ``next_cursor``."""
        return self._paginate(f"/stocks/{_seg(q)}/bulk-block-deals", _range_params(kwargs), "deals")

    def fii_dii(self, from_: Optional[str] = None, to: Optional[str] = None,
                segment: Optional[str] = None) -> Response:
        """``GET /market-fii-dii-flow``: daily FII/DII net cash flow (Rs crore).

        A window spans at most 366 days; data starts 2006-04-04.
        """
        return self.get("/market-fii-dii-flow", **{"from": from_, "to": to}, segment=segment)

    # ------------------------------------------------------ filings, events

    def events(
        self,
        q: str,
        days: Optional[int] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        category: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> Response:
        """``GET /stocks/{q}/events``: BSE corporate announcements (Reg-30 filings).

        Without a range: trailing ``days`` (1..365). A ``from_``/``to`` range
        (up to 10 years) pages with ``cursor``; see :meth:`iter_events`.
        """
        return self.get(f"/stocks/{_seg(q)}/events", days=days, **{"from": from_, "to": to},
                        category=category, limit=limit, cursor=cursor)

    announcements = events

    def iter_events(self, q: str, **kwargs: Any) -> Iterator[Dict[str, Any]]:
        """Yield every announcement in the window, following ``meta.next_cursor``."""
        return self._paginate(f"/stocks/{_seg(q)}/events", _range_params(kwargs), "events")

    iter_announcements = iter_events

    def documents(
        self,
        q: str,
        days: Optional[int] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        document_type: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> Response:
        """``GET /stocks/{q}/documents``: filings with a document (results, annual reports,
        presentations, call transcripts, ...) and their original ``source_url``."""
        return self.get(f"/stocks/{_seg(q)}/documents", days=days, **{"from": from_, "to": to},
                        document_type=document_type, limit=limit, cursor=cursor)

    def iter_documents(self, q: str, **kwargs: Any) -> Iterator[Dict[str, Any]]:
        """Yield every document in the window, following ``meta.next_cursor``."""
        return self._paginate(f"/stocks/{_seg(q)}/documents", _range_params(kwargs), "documents")

    def corporate_actions(
        self,
        q: str,
        years: Optional[int] = None,
        from_: Optional[str] = None,
        to: Optional[str] = None,
        types: Optional[Symbols] = None,
    ) -> Response:
        """``GET /stocks/{q}/corporate-actions``: splits, bonuses, dividends, buybacks, ..."""
        return self.get(f"/stocks/{_seg(q)}/corporate-actions", years=years,
                        **{"from": from_, "to": to}, types=_join(types) if types else None)

    def dividends(self, q: str, years: Optional[int] = None,
                  from_: Optional[str] = None, to: Optional[str] = None) -> Response:
        """``GET /stocks/{q}/dividends``: dividend history."""
        return self.get(f"/stocks/{_seg(q)}/dividends", years=years, **{"from": from_, "to": to})

    # ---------------------------------------------------------------- misc

    def freshness(self) -> Response:
        """``GET /freshness``: when each dataset was last refreshed."""
        return self.get("/freshness")


# ---------------------------------------------------------------- helpers

def _seg(value: str) -> str:
    from urllib.parse import quote

    value = str(value).strip()
    if not value:
        raise ValueError("A symbol, ISIN or BSE code is required")
    return quote(value, safe="")


def _join(symbols: Optional[Symbols]) -> Optional[str]:
    if symbols is None:
        return None
    if isinstance(symbols, str):
        return symbols
    return ",".join(str(s).strip() for s in symbols)


def _clean_params(params: Mapping[str, Any], stringify: bool = True) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for key, value in params.items():
        if value is None:
            continue
        if key.endswith("_") and key[:-1] in ("from", "type"):
            key = key[:-1]
        if stringify and isinstance(value, bool):
            value = "true" if value else "false"
        elif stringify and isinstance(value, (list, tuple)):
            value = ",".join(str(v) for v in value)
        out[key] = value
    return out


def _range_params(kwargs: Dict[str, Any]) -> Dict[str, Any]:
    kwargs = dict(kwargs)
    kwargs.pop("cursor", None)
    return _clean_params(kwargs, stringify=False)


def _lookup(body: Mapping[str, Any], key: str) -> Any:
    for container in (body.get("data"), body.get("meta"), body):
        if isinstance(container, dict) and key in container:
            return container[key]
    return None


__all__: List[str] = ["Client", "DEFAULT_BASE_URL"]
