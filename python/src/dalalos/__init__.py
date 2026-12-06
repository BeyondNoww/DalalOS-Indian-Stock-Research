"""Python client for DalalOS: NSE/BSE company financials, shareholding, filings,
corporate actions, insider trades, FII/DII flows and end-of-day prices.

    from dalalos import Client
    c = Client()            # reads DALALOS_API_KEY
    c.quote("RELIANCE")
"""

from ._version import __version__
from .client import DEFAULT_BASE_URL, Client
from .errors import (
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
from .response import Response, to_frame

__all__ = [
    "__version__",
    "Client",
    "DEFAULT_BASE_URL",
    "Response",
    "to_frame",
    "DalalOSError",
    "BadRequestError",
    "AuthenticationError",
    "QuotaExceededError",
    "PermissionDeniedError",
    "NotFoundError",
    "ConflictError",
    "RateLimitError",
    "ServerError",
]
