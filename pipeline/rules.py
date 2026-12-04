"""Phase 2 — Turn raw measures into CriterionResult using rules/<club>.yaml + rules/criteria_catalog.yaml."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

from .metrics import Measure
from .schemas import ClubType, CriterionResult, Status, View

RULES_DIR = Path(__file__).resolve().parent.parent / "rules"


@lru_cache
def load_catalog() -> dict:
    with open(RULES_DIR / "criteria_catalog.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


@lru_cache
def load_rules(club: ClubType) -> dict:
    with open(RULES_DIR / f"{club.value}.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def evaluate(criterion_id: str, m: Measure, view: View, club: ClubType) -> CriterionResult:
    catalog = load_catalog().get(criterion_id, {})
    rules = load_rules(club)
    rule = rules["criteria"].get(criterion_id)

    def not_evaluated(reason: str) -> CriterionResult:
        return CriterionResult(criterion_id, Status.NOT_EVALUATED, m.value, confidence=round(m.confidence, 2),
                               key_frame=m.key_frame, reason=reason, details=m.details)

    if view.value not in catalog.get("views", []):
        return not_evaluated(f"Non mesurable en vue {view.value}")
    if m.value is None:
        return not_evaluated(m.reason or "Mesure indisponible")
    if rule is None:
        return not_evaluated("Pas de seuil défini")
    if m.confidence < rule.get("min_confidence", rules.get("min_confidence", 0.5)):
        return not_evaluated(f"Confiance trop faible ({m.confidence:.2f})")

    ok_lo, ok_hi = rule["ok"]
    warn_lo, warn_hi = rule.get("warning", rule["ok"])
    if ok_lo <= m.value <= ok_hi:
        status = Status.OK
    elif warn_lo <= m.value <= warn_hi:
        status = Status.WARNING
    else:
        status = Status.FAULT
    details = dict(m.details)
    if status != Status.OK:
        details["deviation"] = "too_high" if m.value > ok_hi else "too_low"
    return CriterionResult(criterion_id, status, round(float(m.value), 3), rule.get("unit"),
                           target=f"{ok_lo} – {ok_hi}", confidence=round(m.confidence, 2),
                           key_frame=m.key_frame, reason=m.reason, details=details)


def evaluate_all(measures: dict[str, Measure], view: View, club: ClubType) -> list[CriterionResult]:
    return [evaluate(cid, m, view, club) for cid, m in measures.items()]
