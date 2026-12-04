import numpy as np

from pipeline.metrics import joint_angle, tempo_ratio
from pipeline.schemas import SwingEvent


def test_tempo_ratio():
    events = {SwingEvent.ADDRESS: 0, SwingEvent.TOP: 180, SwingEvent.IMPACT: 240}
    assert tempo_ratio(events) == 3.0


def test_joint_angle_straight():
    a, b, c = np.array([0, 0]), np.array([1, 0]), np.array([2, 0])
    assert abs(joint_angle(a, b, c) - 180) < 1e-6
