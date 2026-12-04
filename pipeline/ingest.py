"""Phase 0/1 — Download from Google Drive and normalize videos (rotation, fps, left-handed mirror)."""
from __future__ import annotations

from pathlib import Path

from .schemas import VideoMeta


def download_from_drive(folder_id: str, dest: Path) -> list[Path]:
    """Download raw videos from the Drive folder (service account). TODO phase 0."""
    raise NotImplementedError


def normalize(src: Path, meta: VideoMeta, dest: Path) -> Path:
    """ffmpeg: apply rotation metadata, keep native fps, mirror if left-handed. TODO phase 1."""
    raise NotImplementedError
