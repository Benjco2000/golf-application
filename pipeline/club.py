"""Phase 1 — Club detection (grip, shaft, club head). Evaluate GolfPose first, else fine-tuned YOLO-pose."""
from __future__ import annotations

from pathlib import Path

import numpy as np


def extract_club(video: Path) -> np.ndarray:
    """Return array (n_frames, 3, 3): [grip, mid_shaft, club_head] x (x, y, confidence). TODO."""
    raise NotImplementedError
