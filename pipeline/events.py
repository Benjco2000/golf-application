"""Phase 1 — Swing event detection (8 GolfDB events).

v0: heuristic on wrist speed/height. v1: SwingNet pre-trained on GolfDB, validated on our 240 fps videos.
"""
from __future__ import annotations

import numpy as np

from .schemas import SwingEvent


def detect_events_heuristic(keypoints: np.ndarray, fps: float) -> dict[SwingEvent, int]:
    """Address = last still frame before motion; top = highest wrists; impact = max wrist speed near
    address height; finish = motion stops after impact. TODO."""
    raise NotImplementedError
