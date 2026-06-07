"""
models/contact.py
Dataclass representing a decision-maker contact discovered via Prospeo.
"""

from dataclasses import dataclass, field


@dataclass
class Contact:
    first_name: str
    last_name: str
    job_title: str
    company_name: str
    linkedin_url: str
    email: str = ""           # populated from Prospeo

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def __hash__(self) -> int:
        return hash(self.linkedin_url.lower())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Contact):
            return False
        return self.linkedin_url.lower() == other.linkedin_url.lower()

    def __repr__(self) -> str:
        return (
            f"Contact(name={self.full_name!r}, title={self.job_title!r}, "
            f"company={self.company_name!r}, email={self.email!r})"
        )
