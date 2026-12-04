import numpy as np

from pipeline.metrics import joint_angle, tempo_ratio, tilt_from_vertical
from pipeline.schemas import SwingEvent


def test_tempo_ratio():
    events = {SwingEvent.ADDRESS: 0, SwingEvent.TOP: 180, SwingEvent.IMPACT: 240}
    assert tempo_ratio(events) == 3.0


def test_joint_angle_straight():
    a, b, c = np.array([0, 0]), np.array([1, 0]), np.array([2, 0])
    assert abs(joint_angle(a, b, c) - 180) < 1e-6


def test_tilt_from_vertical():
    # image coords: y grows downwards; shoulders up-right of hips → leaning right by 45°
    assert abs(tilt_from_vertical(np.array([0, 10]), np.array([10, 0]), facing=1) - 45) < 1e-6
    assert abs(tilt_from_vertical(np.array([0, 10]), np.array([10, 0]), facing=-1) + 45) < 1e-6
