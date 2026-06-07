"""
models/email_record.py
Dataclass tracking an outreach email's send status.
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class EmailRecord:
    contact_email: str
    contact_name: str
    company_name: str
    subject: str
    body: str
    sent: bool = False
    error: str = ""
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def __repr__(self) -> str:
        status = "SENT" if self.sent else f"FAILED({self.error})"
        return f"EmailRecord(to={self.contact_email!r}, status={status})"
