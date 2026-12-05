"""Phase 1 — Visual outputs: annotated video (skeleton + current phase) and key-frame images."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Optional

import cv2
import numpy as np

from .ingest import ffmpeg_exe
from .pose import SKELETON
from .schemas import SwingEvent

EVENT_LABELS_FR = {
    SwingEvent.ADDRESS: "Adresse", SwingEvent.TOE_UP: "Takeaway", SwingEvent.MID_BACKSWING: "Mi-montee",
    SwingEvent.TOP: "Top", SwingEvent.MID_DOWNSWING: "Mi-descente", SwingEvent.IMPACT: "Impact",
    SwingEvent.MID_FOLLOW_THROUGH: "Mi-traversee", SwingEvent.FINISH: "Finish",
}
KEY_EVENTS = [SwingEvent.ADDRESS, SwingEvent.TOP, SwingEvent.IMPACT, SwingEvent.FINISH]


def draw_skeleton(frame: np.ndarray, pts: np.ndarray, color=(0, 255, 255)) -> np.ndarray:
    th = max(2, frame.shape[0] // 300)
    for a, b in SKELETON:
        if not (np.isnan(pts[a]).any() or np.isnan(pts[b]).any()):
            cv2.line(frame, tuple(int(c) for c in pts[a][:2]), tuple(int(c) for c in pts[b][:2]), color, th)
    for p in pts:
        if not np.isnan(p).any():
            cv2.circle(frame, (int(p[0]), int(p[1])), th + 1, (0, 0, 255), -1)
    return frame


def _label(frame: np.ndarray, text: str, line: int = 0) -> None:
    scale = frame.shape[0] / 900
    y = int(40 * scale * (line + 1))
    cv2.putText(frame, text, (15, y), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 5, cv2.LINE_AA)
    cv2.putText(frame, text, (15, y), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), 2, cv2.LINE_AA)


def current_phase(t: int, events: dict[SwingEvent, Optional[int]]) -> str:
    passed = [(f, e) for e, f in events.items() if f is not None and f <= t]
    return EVENT_LABELS_FR[max(passed)[1]] if passed else ""


def render(video: Path, kp: np.ndarray, events: dict[SwingEvent, Optional[int]], out_dir: Path) -> dict:
    """Write annotated.mp4 and keyframes/<event>.jpg. Returns {event: jpg path}."""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "keyframes").mkdir(exist_ok=True)
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    tmp = out_dir / "annotated_tmp.mp4"
    writer, keyframes, t = None, {}, 0
    wanted = {f: e for e, f in events.items() if f is not None and e in KEY_EVENTS}
    while True:
        ok, frame = cap.read()
        if not ok or t >= len(kp):
            break
        draw_skeleton(frame, kp[t])
        _label(frame, f"{t:04d}  {current_phase(t, events)}")
        if writer is None:
            writer = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*"mp4v"), fps, (frame.shape[1], frame.shape[0]))
        writer.write(frame)
        if t in wanted:
            path = out_dir / "keyframes" / f"{wanted[t].value}.jpg"
            cv2.imwrite(str(path), frame)
            keyframes[wanted[t]] = path
        t += 1
    cap.release()
    if writer:
        writer.release()
        # re-encode to H.264 so it plays everywhere (browser, phone)
        subprocess.run([ffmpeg_exe(), "-v", "error", "-y", "-i", str(tmp), "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "23", "-pix_fmt", "yuv420p", str(out_dir / "annotated.mp4")], check=True)
        tmp.unlink()
    return keyframes


def contact_sheet(keyframes: dict, out: Path, height: int = 480) -> Optional[Path]:
    imgs = []
    for e in KEY_EVENTS:
        if e in keyframes:
            im = cv2.imread(str(keyframes[e]))
            im = cv2.resize(im, (int(im.shape[1] * height / im.shape[0]), height))
            imgs.append(im)
    if not imgs:
        return None
    cv2.imwrite(str(out), np.hstack(imgs))
    return out
