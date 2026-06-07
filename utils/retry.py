"""
utils/retry.py
Reusable exponential-backoff retry decorator.

Retries on:  429, 500, 502, 503, 504
Pattern:     1 s → 2 s → 4 s → 8 s  (configurable base and max attempts)
"""

import time
import functools
from typing import Callable, Any, Type
import requests

from config import config
from utils.logger import log


def retry(
    max_attempts: int | None = None,
    backoff_base: int | None = None,
    retry_status_codes: set[int] | None = None,
    exceptions: tuple[Type[Exception], ...] = (requests.exceptions.RequestException,),
) -> Callable:
    """
    Decorator factory — wraps a function with exponential-backoff retry logic.

    Args:
        max_attempts:       Total attempts (default: config.MAX_RETRIES).
        backoff_base:       Base seconds for backoff (default: config.RETRY_BACKOFF_BASE).
        retry_status_codes: HTTP status codes that trigger a retry.
        exceptions:         Exception types that trigger a retry.
    """
    _max = max_attempts or config.MAX_RETRIES
    _base = backoff_base or config.RETRY_BACKOFF_BASE
    _codes = retry_status_codes or config.RETRY_STATUS_CODES

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None

            for attempt in range(1, _max + 1):
                try:
                    result = func(*args, **kwargs)

                    # If the function returns a requests.Response, check status
                    if isinstance(result, requests.Response):
                        if result.status_code in _codes:
                            wait = _base * (2 ** (attempt - 1))
                            log(
                                "RETRY",
                                "WARN",
                                f"{func.__name__} attempt {attempt}/{_max} — "
                                f"HTTP {result.status_code}. Retrying in {wait}s.",
                            )
                            time.sleep(wait)
                            continue

                    return result

                except exceptions as exc:
                    last_exception = exc
                    wait = _base * (2 ** (attempt - 1))
                    log(
                        "RETRY",
                        "WARN",
                        f"{func.__name__} attempt {attempt}/{_max} — "
                        f"{type(exc).__name__}: {exc}. Retrying in {wait}s.",
                    )
                    if attempt < _max:
                        time.sleep(wait)

            # Exhausted all attempts
            log(
                "RETRY",
                "ERROR",
                f"{func.__name__} failed after {_max} attempts.",
            )
            if last_exception:
                raise last_exception

        return wrapper

    return decorator
