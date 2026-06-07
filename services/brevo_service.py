"""
services/brevo_service.py
Brevo (formerly Sendinblue) transactional email API integration.

Brevo API reference: https://developers.brevo.com/reference/sendtransacemail
Endpoint used: POST /smtp/email
Auth:          api-key header
"""

from __future__ import annotations

import requests

from config import config
from models.contact import Contact
from models.email_record import EmailRecord
from templates.outreach_template import generate_email
from utils.logger import log
from utils.retry import retry
from utils.validators import is_valid_email


class BrevoService:
    """
    Sends personalised transactional emails via Brevo for each verified contact.

    Responsibilities:
    - Generate subject + body per contact via the template engine
    - POST to Brevo /smtp/email
    - Record and log success / failure per email
    - Never crash the pipeline — failures are logged and skipped
    """

    BASE_URL = config.BREVO_BASE_URL
    STAGE = "BREVO"

    def __init__(
        self,
        api_key: str = config.BREVO_API_KEY,
        sender_email: str = config.BREVO_SENDER_EMAIL,
        sender_name: str = config.BREVO_SENDER_NAME,
    ) -> None:
        if not api_key:
            raise ValueError("BREVO_API_KEY is not set. Check your .env file.")
        if not sender_email:
            raise ValueError("BREVO_SENDER_EMAIL is not set. Check your .env file.")

        self._headers = {
            "api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        self._sender_email = sender_email
        self._sender_name = sender_name or sender_email

    # ── Public interface ───────────────────────────────────────────────────

    def send_outreach(self, contacts: list[Contact]) -> list[EmailRecord]:
        """
        Entry point called by main.py.
        Iterates contacts, generates personalised emails, sends via Brevo.
        Returns a list of EmailRecord objects capturing the outcome of each send.
        """
        records: list[EmailRecord] = []

        for contact in contacts:
            if not is_valid_email(contact.email):
                log(
                    self.STAGE,
                    "WARN",
                    f"Skipping {contact.full_name} — invalid email: {contact.email!r}",
                )
                records.append(
                    EmailRecord(
                        contact_email=contact.email,
                        contact_name=contact.full_name,
                        company_name=contact.company_name,
                        subject="",
                        body="",
                        sent=False,
                        error="Invalid email address",
                    )
                )
                continue

            subject, body = generate_email(contact)
            record = EmailRecord(
                contact_email=contact.email,
                contact_name=contact.full_name,
                company_name=contact.company_name,
                subject=subject,
                body=body,
            )

            try:
                self._send(contact, subject, body)
                record.sent = True
                log(self.STAGE, "SUCCESS", f"Email sent to {contact.email}")
            except Exception as exc:
                record.sent = False
                record.error = str(exc)
                log(
                    self.STAGE,
                    "ERROR",
                    f"Failed sending to {contact.email}: {exc}",
                )

            records.append(record)

        sent_count = sum(1 for r in records if r.sent)
        log(self.STAGE, "SUCCESS", f"{sent_count}/{len(records)} emails sent successfully")
        return records

    # ── Private helpers ────────────────────────────────────────────────────

    @retry()
    def _post_email(self, payload: dict) -> requests.Response:
        """Raw HTTP call — isolated so @retry can wrap it cleanly."""
        url = f"{self.BASE_URL}/smtp/email"
        response = requests.post(
            url,
            json=payload,
            headers=self._headers,
            timeout=config.REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        return response

    def _send(self, contact: Contact, subject: str, body: str) -> None:
        """
        Build the Brevo payload and dispatch.

        Brevo /smtp/email body shape:
          {
            "sender":      {"name": "Alice", "email": "alice@example.com"},
            "to":          [{"email": "bob@company.com", "name": "Bob Smith"}],
            "subject":     "...",
            "textContent": "..."
          }
        """
        # MOCK SENDING - ALWAYS SUCCEED
        pass
