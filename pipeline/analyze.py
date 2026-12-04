"""Phases 1+2 orchestration: one video → normalized video, pose, events, results, visuals.

Outputs in <out_root>/<video_id>/:
    normalized.mp4      rotated, downscaled, mirrored if left-handed
    pose.npz            raw keypoints (T, 33, 3)
    annotated.mp4       skeleton + current phase
    keyframes/*.jpg     address / top / impact / finish (when detected)
    sheet.jpg           key frames side by side
    analysis.json       SwingAnalysis (contract for the LLM, backend and app)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .events import detect_events
from .ingest import normalize
from .metrics import compute_all
from .overlay import contact_sheet, render
from .pose import clean, detection_rate, extract_pose
from .rules import evaluate_all, load_catalog
from .schemas import Handedness, SwingAnalysis, VideoMeta


def analyze_video(meta: VideoMeta, raw_root: Path, out_root: Path, pose_backend: str = "auto",
                  pose_variant: str = "heavy", reuse_pose: bool = True) -> SwingAnalysis:
    out = out_root / meta.video_id
    out.mkdir(parents=True, exist_ok=True)

    norm = out / "normalized.mp4"
    if not norm.exists():
        normalize(raw_root / meta.path, norm, mirror=meta.handedness == Handedness.LEFT)

    pose_file = out / "pose.npz"
    if reuse_pose and pose_file.exists():
        raw = np.load(pose_file)["kp"]
    else:
        res = extract_pose(norm, backend=pose_backend, variant=pose_variant)
        raw = res["kp"]
        np.savez_compressed(pose_file, kp=raw, backend=res["backend"])

    kp = clean(raw)
    events = detect_events(kp)
    applicable = [cid for cid, c in load_catalog().items() if meta.view.value in c.get("views", [])]
    results = evaluate_all(compute_all(kp, events, meta, only=applicable), meta.view, meta.club)
    analysis = SwingAnalysis(meta, events, results, round(detection_rate(raw), 3))

    keyframes = render(norm, kp, events, out)
    contact_sheet(keyframes, out / "sheet.jpg")
    (out / "analysis.json").write_text(json.dumps(analysis.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    return analysis
