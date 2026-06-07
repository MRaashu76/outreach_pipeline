"""
templates/outreach_template.py
Generates personalised cold outreach email subject and body.

Rules:
- Body ≤ 120 words
- Uses first_name, company_name, job_title
- Professional, concise, clear CTA
"""

from __future__ import annotations

from models.contact import Contact
from config import config


def generate_subject(contact: Contact) -> str:
    """
    Short, professional subject line personalised to job title.
    """
    title_lower = contact.job_title.lower()

    if any(t in title_lower for t in ("ceo", "founder", "co-founder")):
        return f"Quick question for you, {contact.first_name}"

    if any(t in title_lower for t in ("cto", "vp engineering", "head of engineering", "vp technology")):
        return f"Helping engineering leaders at {contact.company_name}"

    if any(t in title_lower for t in ("vp product", "head of product")):
        return f"A thought on product growth at {contact.company_name}"

    # Generic fallback
    return f"A quick note for {contact.first_name} at {contact.company_name}"


def generate_body(contact: Contact) -> str:
    """
    Personalised email body ≤ 120 words.
    Uses a role-aware opening, a brief value proposition, and a clear CTA.
    """
    title_lower = contact.job_title.lower()

    if any(t in title_lower for t in ("ceo", "founder", "co-founder")):
        opening = (
            f"Building {contact.company_name} is no small feat — "
            f"scaling the right way takes the right partnerships."
        )
    elif any(t in title_lower for t in ("cto", "vp engineering", "head of engineering", "vp technology")):
        opening = (
            f"Engineering teams at companies like {contact.company_name} "
            f"often hit bottlenecks that slow down shipping velocity."
        )
    elif any(t in title_lower for t in ("vp product", "head of product")):
        opening = (
            f"Product leaders at {contact.company_name} are constantly "
            f"balancing roadmap priorities with customer impact."
        )
    else:
        opening = (
            f"I came across {contact.company_name} and was impressed "
            f"by the work your team is doing."
        )

    body = f"""\
Hi {contact.first_name},

{opening}

We help teams like yours do more with less — cutting manual effort while \
improving outcomes. Our clients typically see measurable results within \
the first 30 days.

Would you be open to a 15-minute call this week to explore if there's a fit?

Regards,
{config.BREVO_SENDER_NAME}"""

    return body


def generate_email(contact: Contact) -> tuple[str, str]:
    """
    Convenience wrapper — returns (subject, body) tuple.
    Called by brevo_service for each contact.
    """
    return generate_subject(contact), generate_body(contact)
