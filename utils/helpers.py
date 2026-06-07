"""
utils/helpers.py
General-purpose helpers used across multiple pipeline stages.
"""

from __future__ import annotations

from typing import TypeVar, Iterable

T = TypeVar("T")


def deduplicate(items: Iterable[T]) -> list[T]:
    """
    Return a list with duplicates removed while preserving insertion order.
    Items must be hashable (all pipeline dataclasses implement __hash__).
    """
    seen: set = set()
    result: list[T] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


def deduplicate_strings(values: Iterable[str]) -> list[str]:
    """Case-insensitive deduplication for plain strings (domains, emails, URLs)."""
    seen: set[str] = set()
    result: list[str] = []
    for v in values:
        key = v.strip().lower()
        if key and key not in seen:
            seen.add(key)
            result.append(v.strip())
    return result


def safe_get(d: dict, *keys: str, default: object = None) -> object:
    """Safely traverse nested dicts without raising KeyError."""
    current = d
    for k in keys:
        if not isinstance(current, dict):
            return default
        current = current.get(k, default)
    return current
