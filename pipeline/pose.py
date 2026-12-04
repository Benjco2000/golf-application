"""Phase 1 — 2D body pose per frame with MediaPipe (33 landmarks) + gap filling + smoothing.

Backends:
- "tasks"  : MediaPipe Tasks PoseLandmarker (current API). The official model is downloaded
             once into ~/.cache/golf-application/.
- "legacy" : mp.solutions.pose (mediapipe <= 0.10.18), model bundled in the package, no download.
"auto" tries tasks first, then legacy.
"""
from __future__ import annotations

import urllib.request
from pathlib import Path

import cv2
import numpy as np
from scipy.signal import savgol_filter

# MediaPipe landmark indices (person's left/right).
NOSE = 0
L_SHOULDER, R_SHOULDER = 11, 12
L_ELBOW, R_ELBOW = 13, 14
L_WRIST, R_WRIST = 15, 16
L_HIP, R_HIP = 23, 24
L_KNEE, R_KNEE = 25, 26
L_ANKLE, R_ANKLE = 27, 28
L_HEEL, R_HEEL = 29, 30
L_FOOT, R_FOOT = 31, 32

SKELETON = [(11, 12), (11, 13), (13, 15), (12, 14), (14, 16), (11, 23), (12, 24), (23, 24),
            (23, 25), (25, 27), (24, 26), (26, 28), (27, 29), (29, 31), (27, 31), (28, 30), (30, 32), (28, 32)]

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
             "pose_landmarker_{variant}/float16/latest/pose_landmarker_{variant}.task")
CACHE_DIR = Path.home() / ".cache" / "golf-application"


def _tasks_model(variant: str) -> Path:
    path = CACHE_DIR / f"pose_landmarker_{variant}.task"
    if not path.exists():
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(MODEL_URL.format(variant=variant), path)
    return path


class _TasksBackend:
    def __init__(self, variant: str):
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision
        self.mp = mp
        opts = vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(_tasks_model(variant))),
            running_mode=vision.RunningMode.VIDEO, num_poses=1)
        self.landmarker = vision.PoseLandmarker.create_from_options(opts)

    def __call__(self, rgb: np.ndarray, t_ms: int):
        res = self.landmarker.detect_for_video(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb), t_ms)
        if not res.pose_landmarks:
            return None
        return [(p.x, p.y, p.visibility) for p in res.pose_landmarks[0]]


class _LegacyBackend:
    def __init__(self, variant: str):
        import mediapipe as mp
        complexity = {"lite": 0, "full": 1, "heavy": 2}[variant]
        self.pose = mp.solutions.pose.Pose(static_image_mode=False, model_complexity=complexity,
                                           smooth_landmarks=False)

    def __call__(self, rgb: np.ndarray, t_ms: int):
        res = self.pose.process(rgb)
        if res.pose_landmarks is None:
            return None
        return [(p.x, p.y, p.visibility) for p in res.pose_landmarks.landmark]


def make_backend(backend: str = "auto", variant: str = "heavy"):
    if backend in ("auto", "tasks"):
        try:
            return _TasksBackend(variant), "tasks"
        except Exception as e:  # model download blocked, old mediapipe...
            if backend == "tasks":
                raise
            print(f"[pose] Tasks backend unavailable ({type(e).__name__}: {e}); falling back to legacy")
    try:
        return _LegacyBackend(variant), "legacy"
    except Exception:
        if variant != "full":  # heavy legacy model needs a download too; full is bundled
            return _LegacyBackend("full"), "legacy"
        raise


def extract_pose(video: Path, backend: str = "auto", variant: str = "heavy") -> dict:
    """Return {'kp': (T, 33, 3) pixels x, y + visibility (NaN when missing), 'fps', 'width', 'height', 'backend'}."""
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    model, used = make_backend(backend, variant)
    frames, i = [], 0
    w = h = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        h, w = frame.shape[:2]
        lms = model(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), int(i * 1000 / fps))
        frames.append(np.full((33, 3), np.nan) if lms is None else np.array(lms, dtype=float))
        i += 1
    cap.release()
    kp = np.stack(frames) if frames else np.zeros((0, 33, 3))
    kp[:, :, 0] *= w
    kp[:, :, 1] *= h
    return {"kp": kp, "fps": fps, "width": w, "height": h, "backend": used}


def clean(kp: np.ndarray, min_visibility: float = 0.3, window: int = 7) -> np.ndarray:
    """Mask low-visibility points, interpolate gaps, smooth x/y with Savitzky-Golay."""
    kp = kp.copy()
    T = kp.shape[0]
    low = kp[:, :, 2] < min_visibility
    kp[:, :, :2][low] = np.nan
    t = np.arange(T)
    for j in range(kp.shape[1]):
        for c in (0, 1):
            s = kp[:, j, c]
            ok = ~np.isnan(s)
            if ok.sum() >= 2:
                s[~ok] = np.interp(t[~ok], t[ok], s[ok])
                if T > window:
                    s[:] = savgol_filter(s, window_length=window, polyorder=2)
    return kp


def detection_rate(kp: np.ndarray) -> float:
    return float(np.mean(~np.isnan(kp[:, 0, 0]))) if len(kp) else 0.0
