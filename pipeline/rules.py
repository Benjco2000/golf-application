"""Phase 2 — Load rules/<club>.yaml and turn raw measurements into CriterionResult."""
from __future__ import annotations

from pathlib import Path

import yaml

from .schemas import ClubType, CriterionResult, Status, View

RULES_DIR = Path(__file__).resolve().parent.parent / "rules"


def load_rules(club: ClubType) -> dict:
    with open(RULES_DIR / f"{club.value}.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def evaluate(criterion_id: str, value: float | None, view: View, rules: dict,
             confidence: float = 1.0, key_frame: int | None = None) -> CriterionResult:
    rule = rules["criteria"].get(criterion_id)
    if rule is None or value is None or view.value not in rule["views"] or confidence < rule.get("min_confidence", 0.5):
        return CriterionResult(criterion_id, Status.NOT_EVALUATED, value, confidence=confidence)

    ok_lo, ok_hi = rule["ok"]
    warn_lo, warn_hi = rule.get("warning", rule["ok"])
    if ok_lo <= value <= ok_hi:
        status = Status.OK
    elif warn_lo <= value <= warn_hi:
        status = Status.WARNING
    else:
        status = Status.FAULT
    return CriterionResult(criterion_id, status, value, rule.get("unit"),
                           target=f"{ok_lo}–{ok_hi} {rule.get('unit', '')}".strip(),
                           confidence=confidence, key_frame=key_frame)
