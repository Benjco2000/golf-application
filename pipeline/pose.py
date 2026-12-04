"""Phase 1 — 2D body pose per frame (baseline: MediaPipe Pose) + temporal smoothing."""
from __future__ import annotations

from pathlib import Path

import numpy as np


def extract_pose(video: Path) -> np.ndarray:
    """Return array (n_frames, n_keypoints, 3) = x, y, visibility (normalized coords). TODO."""
    raise NotImplementedError


def smooth(keypoints: np.ndarray, fps: float) -> np.ndarray:
    """Temporal smoothing (e.g. Savitzky-Golay / One-Euro). TODO."""
    raise NotImplementedError
