import numpy as np

from pipeline.events import detect_events
from pipeline.pose import L_HIP, L_SHOULDER, L_WRIST, R_HIP, R_SHOULDER, R_WRIST
from pipeline.schemas import SwingEvent as E


def synthetic_swing(with_address: bool = True) -> np.ndarray:
    """Hands height in torso units: still at address, up to the top, fast down, up to finish."""
    h = np.concatenate([
        np.zeros(20) if with_address else np.empty(0),   # address
        np.linspace(0, 1.2, 60),                          # backswing
        np.full(10, 1.2),                                 # top
        np.linspace(1.2, 0, 10),                          # downswing (fast)
        np.linspace(0, 1.1, 30),                          # follow-through
        np.full(30, 1.1),                                 # finish
    ])
    T = len(h)
    kp = np.zeros((T, 33, 3))
    kp[:, :, 2] = 1.0
    torso = 100.0
    kp[:, [L_HIP, R_HIP], 1] = 500
    kp[:, [L_SHOULDER, R_SHOULDER], 1] = 500 - torso
    kp[:, [L_HIP, L_SHOULDER], 0], kp[:, [R_HIP, R_SHOULDER], 0] = 320, 280
    kp[:, [L_WRIST, R_WRIST], 1] = (500 - h * torso)[:, None]
    kp[:, [L_WRIST, R_WRIST], 0] = 300
    return kp


def test_events_full_swing():
    ev = detect_events(synthetic_swing())
    assert ev[E.ADDRESS] is not None and 18 <= ev[E.ADDRESS] <= 22
    assert 75 <= ev[E.TOP] <= 90
    assert 98 <= ev[E.IMPACT] <= 101
    assert ev[E.FINISH] > ev[E.IMPACT]
    assert ev[E.ADDRESS] < ev[E.MID_BACKSWING] < ev[E.TOP] < ev[E.MID_DOWNSWING] <= ev[E.IMPACT]


def test_events_without_address():
    kp = synthetic_swing(with_address=False)[30:]   # video starts mid-backswing
    ev = detect_events(kp)
    assert ev[E.ADDRESS] is None
    assert ev[E.TOP] is not None and ev[E.IMPACT] > ev[E.TOP]
