"""Phase 1 — Swing event detection (8 GolfDB events), heuristic v0 on the hands trajectory.

Signals (normalized by torso length so they are camera-distance independent):
- h(t): height of the hands above the hip center, in torso units (hips = 0, shoulders ≈ 1)
- v(t): hands speed, torso units / frame

Logic:
- impact  = among the deep local minima of h (≤ min + 0.3), the one with the highest surrounding speed
- top     = highest hands between address (or video start) and impact
- address = last frame before the hands rise from their lowest pre-top level; None if the video starts mid-swing
- finish  = first frame after impact where hands reach 95% of their post-impact maximum
- mid-backswing / mid-downswing / mid-follow-through = hands crossing h = 0.5 (≈ lead arm horizontal)
- toe-up  = hands crossing h = 0.25 in the backswing (approximation until the club is tracked)

v1 (planned): SwingNet trained on GolfDB, validated against these heuristics.
"""
from __future__ import annotations

from typing import Optional

import numpy as np

from .pose import L_HIP, L_SHOULDER, L_WRIST, R_HIP, R_SHOULDER, R_WRIST
from .schemas import SwingEvent

MID_LEVEL = 0.5
TOE_UP_LEVEL = 0.25
ADDRESS_TOLERANCE = 0.03   # torso units above the lowest pre-top hands height


def hand_signals(kp: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    hands = kp[:, [L_WRIST, R_WRIST], :2].mean(axis=1)
    shoulders = kp[:, [L_SHOULDER, R_SHOULDER], :2].mean(axis=1)
    hips = kp[:, [L_HIP, R_HIP], :2].mean(axis=1)
    torso = float(np.nanmedian(np.linalg.norm(shoulders - hips, axis=1)))
    h = (hips[:, 1] - hands[:, 1]) / torso
    v = np.r_[0.0, np.linalg.norm(np.diff(hands, axis=0), axis=1)] / torso
    return h, v, torso


def _crossing(h: np.ndarray, start: int, end: int, level: float, upward: bool) -> Optional[int]:
    """First frame in [start, end) where h crosses `level` in the given direction."""
    for t in range(max(start, 1), min(end, len(h))):
        if upward and h[t - 1] < level <= h[t]:
            return t
        if not upward and h[t - 1] > level >= h[t]:
            return t
    return None


def detect_events(kp: np.ndarray) -> dict[SwingEvent, Optional[int]]:
    h, v, _ = hand_signals(kp)
    T = len(h)
    win = max(3, T // 10)

    # Impact: among local minima of h, the one with the fastest hands around it.
    # Only deep minima (hands near their lowest) qualify: rules out small dips in the follow-through.
    minima = [t for t in range(1, T - 1)
              if h[t] <= h[t - 1] and h[t] <= h[t + 1] and h[t] <= np.min(h) + 0.3] or [int(np.argmin(h))]
    impact = max(minima, key=lambda t: v[max(0, t - win):t + win].max())

    # Address: last frame before the hands start rising from their lowest pre-top level.
    # None if the hands are never low before the top (video starts mid-swing).
    top_guess = int(np.argmax(h[:impact])) if impact > 0 else 0
    low = h[impact] + 0.15 * (h[top_guess] - h[impact])
    address = None
    if top_guess > 0:
        pre_min = float(h[:top_guess].min())
        if pre_min <= low:
            address = int(np.nonzero(h[:top_guess] <= pre_min + ADDRESS_TOLERANCE)[0][-1])

    top = int(np.argmax(h[(address or 0):impact])) + (address or 0) if impact > (address or 0) else None

    post = h[impact:]
    finish = None
    if len(post) > 1:
        target = h[impact] + 0.95 * (post.max() - h[impact])
        finish = impact + int(np.argmax(post >= target))

    events: dict[SwingEvent, Optional[int]] = {
        SwingEvent.ADDRESS: address,
        SwingEvent.TOE_UP: _crossing(h, address, top, TOE_UP_LEVEL, True) if address is not None else None,
        SwingEvent.MID_BACKSWING: _crossing(h, address, top, MID_LEVEL, True) if address is not None else None,
        SwingEvent.TOP: top,
        SwingEvent.MID_DOWNSWING: _crossing(h, top, impact + 1, MID_LEVEL, False) if top is not None else None,
        SwingEvent.IMPACT: impact,
        SwingEvent.MID_FOLLOW_THROUGH: _crossing(h, impact, finish or T, MID_LEVEL, True),
        SwingEvent.FINISH: finish,
    }
    return events
