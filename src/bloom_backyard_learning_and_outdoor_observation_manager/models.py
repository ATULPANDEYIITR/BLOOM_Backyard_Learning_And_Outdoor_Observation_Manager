"""Backward-compatible generic record model retained for existing callers."""
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

@dataclass
class ProjectRecord:
    """A defensive-copy, timestamped generic record."""
    data: dict[str, Any]
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        if not isinstance(self.data, dict) or not self.data:
            raise ValueError("data must be a non-empty dictionary")
        self.data = deepcopy(self.data)
