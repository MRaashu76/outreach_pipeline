"""
models/company.py
Dataclass representing a discovered similar company.
"""

from dataclasses import dataclass, field


@dataclass
class Company:
    domain: str
    name: str = ""
    industry: str = ""

    def __hash__(self) -> int:
        return hash(self.domain.lower())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Company):
            return False
        return self.domain.lower() == other.domain.lower()

    def __repr__(self) -> str:
        return f"Company(domain={self.domain!r}, name={self.name!r})"
