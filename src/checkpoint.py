"""Gestión del Human Checkpoint."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class HumanCheckpointDecision:
    ai_recommended_model: str | None = None
    selected_model: str | None = None
    decision_status: str = "pending"  # pending | confirmed | rejected
    founder_comment: str = ""
    modified_inputs: dict[str, Any] = field(default_factory=dict)
    confirmed_at_utc: str | None = None

    def confirm(self, selected_model: str, founder_comment: str = "", modified_inputs: dict[str, Any] | None = None) -> None:
        self.selected_model = selected_model
        self.founder_comment = founder_comment.strip()
        self.modified_inputs = modified_inputs or {}
        self.decision_status = "confirmed"
        self.confirmed_at_utc = datetime.now(timezone.utc).isoformat()

    def reject(self, founder_comment: str = "") -> None:
        self.decision_status = "rejected"
        self.founder_comment = founder_comment.strip()
        self.confirmed_at_utc = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
