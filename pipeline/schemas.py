"""Data contracts shared by the whole pipeline (and later the backend / mobile app)."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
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
    LEFT = "left"      # videos are mirrored at normalization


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
    NOT_EVALUATED = "not_evaluated"   # wrong view, low confidence, not implemented...


@dataclass
class VideoMeta:
    video_id: str
    swing_id: str
    file_name: str
    path: str                          # path relative to the raw root
    view: View
    club: ClubType
    fps: float
    n_frames: int
    duration_s: float
    capture_time: Optional[str] = None
    slowmo_rendered: bool = False      # iPhone slow-mo exported at 30 fps: real timing is lost
    handedness: Handedness = Handedness.RIGHT
    player: str = "benjamin"

    @property
    def real_timing(self) -> bool:
        """True when frame indices map linearly to real time at >= 120 fps."""
        return self.fps >= 120 and not self.slowmo_rendered


@dataclass
class CriterionResult:
    criterion_id: str                  # e.g. "early_extension" (see docs/CRITERIA.md)
    status: Status
    value: Optional[float] = None
    unit: Optional[str] = None
    target: Optional[str] = None       # human-readable target from rules/<club>.yaml
    confidence: float = 0.0            # 0..1
    key_frame: Optional[int] = None    # frame index to show in the UI
    reason: Optional[str] = None       # why not evaluated / how it was judged
    details: dict = field(default_factory=dict)


@dataclass
class SwingAnalysis:
    meta: VideoMeta
    events: dict[SwingEvent, Optional[int]]  # event -> frame index (None = not in the video)
    results: list[CriterionResult]
    pose_detection_rate: float = 0.0

    def to_dict(self) -> dict:
        d = asdict(self)
        d["meta"] = {k: (v.value if isinstance(v, Enum) else v) for k, v in asdict(self.meta).items()}
        d["events"] = {e.value: (None if f is None else int(f)) for e, f in self.events.items()}
        d["results"] = [{**asdict(r), "status": r.status.value} for r in self.results]
        return d
