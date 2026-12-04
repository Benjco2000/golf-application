"""Data contracts shared by the whole pipeline (and later the backend / mobile app)."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class View(str, Enum):
    FACE_ON = "face_on"
    DTL = "dtl"


class ClubType(str, Enum):
    DRIVER = "driver"
    WOOD = "wood"      # fairway woods + hybrids
    IRON = "iron"


class Handedness(str, Enum):
    RIGHT = "right"
    LEFT = "left"      # videos are mirrored at ingestion


class SwingEvent(str, Enum):
    """The 8 GolfDB events."""
    ADDRESS = "address"
    TOE_UP = "toe_up"
    MID_BACKSWING = "mid_backswing"
    TOP = "top"
    MID_DOWNSWING = "mid_downswing"
    IMPACT = "impact"
    MID_FOLLOW_THROUGH = "mid_follow_through"
    FINISH = "finish"


class Status(str, Enum):
    OK = "ok"
    WARNING = "warning"
    FAULT = "fault"
    NOT_EVALUATED = "not_evaluated"   # wrong view, low confidence, missing club...


@dataclass
class VideoMeta:
    video_id: str
    swing_id: str
    view: View
    club: ClubType
    fps: float
    handedness: Handedness = Handedness.RIGHT


@dataclass
class CriterionResult:
    criterion_id: str                  # e.g. "early_extension" (see docs/CRITERIA.md)
    status: Status
    value: Optional[float] = None
    unit: Optional[str] = None
    target: Optional[str] = None       # human-readable target from rules/<club>.yaml
    confidence: float = 0.0            # 0..1
    key_frame: Optional[int] = None    # frame index to show in the UI
    details: dict = field(default_factory=dict)


@dataclass
class SwingAnalysis:
    meta: VideoMeta
    events: dict[SwingEvent, int]      # event -> frame index
    results: list[CriterionResult]
