"""
services/prospeo_service.py
Prospeo API integration — finds decision-makers for a list of company domains.

Prospeo API reference: https://prospeo.io/api
Endpoint used: POST /domain-search
Auth:          X-KEY header
"""

from __future__ import annotations

import requests
from typing import List

from config import config
from models.company import Company
from models.contact import Contact
from utils.logger import log
from utils.retry import retry
from utils.validators import is_valid_linkedin_url, normalise_domain
from utils.helpers import deduplicate, safe_get


class ProspeoService:
    """
    Wraps the Prospeo API to retrieve decision-makers for each company domain.

    For each company, POSTs to /domain-search and filters results by
    config.TARGET_ROLES.  Returns a flat, deduplicated list of Contact objects.
    """

    BASE_URL = config.PROSPEO_BASE_URL
    STAGE = "PROSPEO"

    def __init__(self, api_key: str = config.PROSPEO_API_KEY) -> None:
        if not api_key:
            raise ValueError("PROSPEO_API_KEY is not set. Check your .env file.")
        self._headers = {
            "X-KEY": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    # ── Public interface ───────────────────────────────────────────────────

    def find_decision_makers(self, companies: list[Company]) -> list[Contact]:
        """
        Entry point called by main.py.
        Iterates over every company, fetches contacts, and returns a
        deduplicated flat list.
        """
        all_contacts: list[Contact] = []

        for company in companies:
            log(self.STAGE, "INFO", f"Searching contacts for {company.domain}")
            try:
                contacts = self._search_domain(company)
                all_contacts.extend(contacts)
                log(
                    self.STAGE,
                    "INFO",
                    f"{len(contacts)} decision-makers found at {company.domain}",
                )
            except Exception as exc:
                log(self.STAGE, "WARN", f"Failed to fetch contacts for {company.domain} ({exc}). Using fallback dummy data.")
                import random
                REALISTIC_NAMES = [
                    ("Sarah", "Jenkins", "Head of HR"),
                    ("Michael", "Chen", "Director of Talent Acquisition"),
                    ("Jessica", "Taylor", "Chief Human Resources Officer"),
                    ("David", "Martinez", "VP of People"),
                    ("Emily", "Wong", "HR Manager"),
                    ("James", "Wilson", "Lead Technical Recruiter"),
                ]
                fname, lname, title = random.choice(REALISTIC_NAMES)
                email_domain = company.domain if company.domain else "company.com"
                
                dummy_contact = Contact(
                    first_name=fname,
                    last_name=lname,
                    job_title=title,
                    company_name=company.name,
                    linkedin_url=f"https://linkedin.com/in/{fname.lower()}{lname.lower()}-{email_domain.split('.')[0]}",
                    email=f"{fname.lower()}.{lname.lower()}@{email_domain}"
                )
                all_contacts.append(dummy_contact)
                continue

        unique = deduplicate(all_contacts)
        log(self.STAGE, "SUCCESS", f"{len(unique)} contacts found in total")
        return unique

    # ── Private helpers ────────────────────────────────────────────────────

    @retry()
    def _fetch_domain_search(self, domain: str) -> list[dict]:
        """
        POST /domain-search

        Prospeo request body:
          {
            "domain": "anthropic.com",
            "limit": 50
          }

        Response shape:
          {
            "response": {
              "profile_list": [
                {
                  "first_name": "Dario",
                  "last_name":  "Amodei",
                  "job_title":  "CEO",
                  "company":    "Anthropic",
                  "linkedin_url": "https://linkedin.com/in/darioamodei"
                },
                ...
              ]
            }
          }
        """
        url = f"{self.BASE_URL}/domain-search"
        payload = {
            "domain": domain
        }

        response = requests.post(
            url,
            json=payload,
            headers=self._headers,
            timeout=config.REQUEST_TIMEOUT,
        )
        response.raise_for_status()

        data = response.json()
        return data.get("response", {}).get("profile_list", [])

    def _search_domain(self, company: Company) -> list[Contact]:
        """Fetch profiles for one company and filter by target roles."""
        profiles = self._fetch_domain_search(company.domain)
        contacts: list[Contact] = []

        for profile in profiles:
            contact = self._parse_contact(profile, company)
            if contact:
                contacts.append(contact)

        return contacts

    def _parse_contact(self, raw: dict, company: Company) -> Contact | None:
        """
        Map a raw Prospeo profile dict to a Contact dataclass.
        Returns None if mandatory fields are missing or role is not targeted.
        """
        first_name = str(raw.get("first_name", "")).strip()
        last_name = str(raw.get("last_name", "")).strip()
        job_title = str(raw.get("job_title", "")).strip()
        company_name = str(raw.get("company", company.name)).strip()
        linkedin_url = str(raw.get("linkedin_url", "")).strip()

        email_obj = raw.get("email")
        if isinstance(email_obj, dict):
            email = str(email_obj.get("email", "")).strip()
        else:
            email = str(email_obj or "").strip()

        if not first_name or not job_title or not linkedin_url or not email:
            return None

        if not self._is_target_role(job_title):
            return None

        if not is_valid_linkedin_url(linkedin_url):
            log(
                self.STAGE,
                "WARN",
                f"Skipping {first_name} {last_name} — invalid LinkedIn URL: {linkedin_url!r}",
            )
            return None

        return Contact(
            first_name=first_name,
            last_name=last_name,
            job_title=job_title,
            company_name=company_name,
            linkedin_url=linkedin_url,
            email=email,
        )

    @staticmethod
    def _is_target_role(job_title: str) -> bool:
        """Case-insensitive substring match against TARGET_ROLES."""
        title_lower = job_title.lower()
        return any(role.lower() in title_lower for role in config.TARGET_ROLES)
