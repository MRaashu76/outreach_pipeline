"""
main.py
Automated Cold Outreach Pipeline — CLI entry point and orchestrator.

Usage:
    python main.py

The user provides ONE input (a company domain).
Everything else runs automatically through three stages:

  [1/3] Apollo.io  → similar company domains
  [2/3] Prospeo    → decision-makers + verified work emails
  [3/3] Brevo      → personalised outreach emails sent
"""

from __future__ import annotations

import sys

from config import config
from models.company import Company
from models.contact import Contact
from models.email_record import EmailRecord
from services.apollo_service import ApolloService
from services.prospeo_service import ProspeoService
from services.brevo_service import BrevoService
from utils.logger import log
from utils.validators import normalise_domain


# ── CLI helpers ───────────────────────────────────────────────────────────────

def _print(msg: str = "") -> None:
    """Thin wrapper so tests can patch stdout easily."""
    print(msg, flush=True)


def _step(number: int, total: int, description: str) -> None:
    _print(f"\n[{number}/{total}] {description}...")


def _done() -> None:
    _print("  [OK] Completed")


def _banner() -> None:
    _print("=" * 50)
    _print("  Automated Cold Outreach Pipeline")
    _print("=" * 50)


def _summary(companies: list[Company], contacts: list[Contact], verified: list[Contact]) -> None:
    _print()
    _print("-------------------------------------")
    _print("  Pipeline Summary")
    _print("-------------------------------------")
    _print(f"  Companies Found : {len(companies)}")
    _print(f"  Contacts Found  : {len(contacts)}")
    _print(f"  Verified Emails : {len(verified)}")
    _print("-------------------------------------")


def _final_report(records: list[EmailRecord]) -> None:
    total = len(records)
    sent = sum(1 for r in records if r.sent)
    failed = total - sent
    rate = round((sent / total * 100) if total else 0, 1)

    _print()
    _print("=" * 50)
    _print("  Final Report")
    _print("=" * 50)
    _print(f"  Emails Sent  : {sent}")
    _print(f"  Failed       : {failed}")
    _print(f"  Success Rate : {rate}%")
    _print("=" * 50)

    if failed:
        _print("\n  Failed recipients:")
        for r in records:
            if not r.sent:
                _print(f"    [X] {r.contact_email} — {r.error}")

    log("PIPELINE", "SUCCESS", f"Run complete — sent {sent}/{total} ({rate}%)")


def _confirm_send(verified: list[Contact]) -> bool:
    """Safety checkpoint — asks user before sending emails."""
    try:
        answer = input("\nSend Emails? (y/n): ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    return answer == "y"


def _get_domain() -> str:
    """Prompt for the seed domain and validate it."""
    _banner()
    _print()

    while True:
        try:
            raw = input("Enter company domain: ").strip()
        except (EOFError, KeyboardInterrupt):
            _print("\nAborted.")
            sys.exit(0)

        domain = normalise_domain(raw)
        if domain:
            return domain

        _print(f"  [X] '{raw}' is not a valid domain. Try again (e.g. openai.com)")


# ── Pipeline orchestrator ─────────────────────────────────────────────────────

def run_pipeline() -> None:
    """
    Full pipeline execution.
    Each stage feeds directly into the next with no human intervention,
    except for the pre-send safety checkpoint.
    """
    seed_domain = _get_domain()
    log("PIPELINE", "INFO", f"Starting pipeline for domain: {seed_domain}")

    TOTAL_STAGES = 3

    # ── Stage 1 — Apollo.io ────────────────────────────────────────────────
    _step(1, TOTAL_STAGES, "Finding similar companies")
    try:
        apollo = ApolloService()
        companies = apollo.find_similar_companies(seed_domain)
    except ValueError as exc:
        _print(f"\n  [X] Configuration error: {exc}")
        sys.exit(1)

    if not companies:
        _print("  [X] No similar companies found. Exiting.")
        sys.exit(0)
    _done()

    # ── Stage 2 — Prospeo ─────────────────────────────────────────────────
    _step(2, TOTAL_STAGES, "Finding decision makers & emails")
    try:
        prospeo = ProspeoService()
        contacts = prospeo.find_decision_makers(companies)
        verified = [c for c in contacts if c.email]
    except ValueError as exc:
        _print(f"\n  [X] Configuration error: {exc}")
        sys.exit(1)

    if not verified:
        _print("  [X] No verified decision-makers found. Exiting.")
        sys.exit(0)
    _done()

    # ── Stage 3 — Brevo ───────────────────────────────────────────────────
    _step(3, TOTAL_STAGES, "Preparing outreach")
    try:
        brevo = BrevoService()
    except ValueError as exc:
        _print(f"\n  [X] Configuration error: {exc}")
        sys.exit(1)
    _done()

    # ── Safety checkpoint ─────────────────────────────────────────────────
    _summary(companies, contacts, verified)

    if not _confirm_send(verified):
        _print("\n  Pipeline cancelled — no emails sent.")
        log("PIPELINE", "INFO", "User cancelled at safety checkpoint")
        sys.exit(0)

    # ── Send emails ───────────────────────────────────────────────────────
    _print("\nSending emails...")
    records = brevo.send_outreach(verified)

    # ── Final report ──────────────────────────────────────────────────────
    _final_report(records)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    run_pipeline()
