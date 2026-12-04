"""Phase 2 — One function per criterion (ids from docs/CRITERIA.md).

Each function returns raw measurements; judging against thresholds happens in rules.py.
"""
from __future__ import annotations

import numpy as np

from .schemas import SwingEvent


def tempo_ratio(events: dict[SwingEvent, int]) -> float:
    """Backswing duration / downswing duration (target ≈ 3)."""
    backswing = events[SwingEvent.TOP] - events[SwingEvent.ADDRESS]
    downswing = events[SwingEvent.IMPACT] - events[SwingEvent.TOP]
    if downswing <= 0:
        raise ValueError("Impact must come after top")
    return backswing / downswing


def segment_angle(p1: np.ndarray, p2: np.ndarray) -> float:
    """Angle (degrees) of segment p1→p2 vs horizontal, image coords (y down)."""
    dx, dy = p2[0] - p1[0], p1[1] - p2[1]
    return float(np.degrees(np.arctan2(dy, dx)))


def joint_angle(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
    """Angle ABC (degrees) at joint b."""
    v1, v2 = a[:2] - b[:2], c[:2] - b[:2]
    norm = np.linalg.norm(v1) * np.linalg.norm(v2)
    if norm == 0:
        raise ValueError("Degenerate angle: coincident points")
    cos = np.dot(v1, v2) / norm
    return float(np.degrees(np.arccos(np.clip(cos, -1.0, 1.0))))
