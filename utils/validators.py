"""
utils/validators.py
Input validation helpers used throughout the pipeline.
All functions return bool — never raise.
"""

import re


# ── Regex patterns ────────────────────────────────────────────────────────────

_DOMAIN_RE = re.compile(
    r"^(?!-)"                          # no leading hyphen
    r"(?:[a-zA-Z0-9-]{1,63}\.)"       # label(s)
    r"+[a-zA-Z]{2,}$"                 # TLD
)

_LINKEDIN_RE = re.compile(
    r"^https?://(www\.)?linkedin\.com/in/[a-zA-Z0-9\-_%]+/?$"
)

_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
)


# ── Public validators ─────────────────────────────────────────────────────────

def is_valid_domain(domain: str) -> bool:
    """Return True if *domain* looks like a real hostname (no scheme, no path)."""
    if not domain or not isinstance(domain, str):
        return False
    domain = domain.strip().lower()
    # Strip accidental scheme
    domain = re.sub(r"^https?://", "", domain).split("/")[0]
    return bool(_DOMAIN_RE.match(domain))


def is_valid_linkedin_url(url: str) -> bool:
    """Return True if *url* is a LinkedIn /in/ profile URL."""
    if not url or not isinstance(url, str):
        return False
    return bool(_LINKEDIN_RE.match(url.strip()))


def is_valid_email(email: str) -> bool:
    """Return True if *email* passes basic RFC-5322 surface validation."""
    if not email or not isinstance(email, str):
        return False
    return bool(_EMAIL_RE.match(email.strip()))


def normalise_domain(domain: str) -> str:
    """
    Strip scheme and trailing path from a domain string.
    Returns empty string if the result is not a valid domain.
    """
    if not domain:
        return ""
    domain = domain.strip().lower()
    domain = re.sub(r"^https?://", "", domain)
    domain = domain.split("/")[0].rstrip(".")
    return domain if is_valid_domain(domain) else ""
