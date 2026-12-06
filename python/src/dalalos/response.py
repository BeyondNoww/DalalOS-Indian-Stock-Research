"""The parsed API response.

``Response`` is a plain ``dict`` holding the JSON body exactly as the API sent
it (``status``, ``data``, ``source``, ``cached_at``, ``stale``, ``as_of``,
``meta`` and so on), so source links and as-of dates are never dropped. It adds
a few read-only conveniences and ``to_frame()`` for pandas users.
"""

from typing import Any, Dict, List, Optional

# Keys under ``data`` that hold the row list, in the order they are tried.
ROW_KEYS = (
    "results",
    "bars",
    "periods",
    "quarters",
    "events",
    "documents",
    "deals",
    "changes",
    "versions",
    "actions",
    "corporate_actions",
    "trades",
    "dividends",
    "metrics",
    "rows",
    "items",
)


class Response(dict):
    """The JSON body of one API call, unchanged, plus a few helpers."""

    def __init__(self, body: Dict[str, Any], headers: Optional[Dict[str, str]] = None, status_code: int = 200):
        super().__init__(body)
        self.headers: Dict[str, str] = dict(headers or {})
        self.status_code = status_code

    @property
    def data(self) -> Any:
        return self.get("data")

    @property
    def meta(self) -> Dict[str, Any]:
        meta = self.get("meta")
        return meta if isinstance(meta, dict) else {}

    @property
    def credits_charged(self) -> Optional[int]:
        """Credits this call used, from ``X-DalalOS-Credits-Charged`` or ``meta``."""
        for name, value in self.headers.items():
            if name.lower() == "x-dalalos-credits-charged":
                try:
                    return int(value)
                except (TypeError, ValueError):
                    return None
        value = self.meta.get("credits_charged")
        return value if isinstance(value, int) else None

    def rows(self, key: Optional[str] = None) -> List[Any]:
        """The row list inside ``data`` (for example ``bars`` or ``events``)."""
        return extract_rows(self.get("data"), key)

    def to_frame(self, key: Optional[str] = None):
        """Return the rows as a pandas DataFrame (needs ``pip install dalalos[pandas]``).

        Nested objects are flattened with ``pandas.json_normalize``, so a
        financials period gives columns such as ``income.revenue``.
        """
        return to_frame(self, key)


def extract_rows(data: Any, key: Optional[str] = None) -> List[Any]:
    if data is None:
        return []
    if isinstance(data, list):
        return data
    if not isinstance(data, dict):
        return [data]
    if key is not None:
        value = data.get(key)
        if value is None:
            raise KeyError(f"'{key}' is not in data; keys are: {', '.join(sorted(data))}")
        return value if isinstance(value, list) else [value]
    for candidate in ROW_KEYS:
        value = data.get(candidate)
        if isinstance(value, list):
            return value
    for value in data.values():
        if isinstance(value, list) and value and all(isinstance(item, dict) for item in value):
            return value
    return [data]


def to_frame(body: Any, key: Optional[str] = None):
    """Turn a response (or its ``data``) into a pandas DataFrame."""
    try:
        import pandas as pd
    except ImportError as exc:  # pragma: no cover - exercised only without pandas
        raise ImportError("to_frame() needs pandas: pip install 'dalalos[pandas]'") from exc
    data = body.get("data") if isinstance(body, dict) and "data" in body else body
    rows = extract_rows(data, key)
    if rows and all(isinstance(row, dict) for row in rows):
        return pd.json_normalize(rows)
    return pd.DataFrame(rows)
