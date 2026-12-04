"""Phase 2 — One function per criterion (ids from docs/CRITERIA.md).

Each function returns a Measure (raw value + confidence + key frame), or a Measure with value=None
and a reason. Judging against thresholds happens in rules.py.

Conventions (right-handed golfer; left-handed videos are mirrored upstream):
- lead side = person's LEFT landmarks, trail side = RIGHT landmarks
- lengths are normalized by stance width (face-on, lateral moves) or torso length (heights, DTL)
- if the address is not in the video, criteria that compare to the address fall back to the top
  as reference, with a lower confidence and an explicit reason
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional

import numpy as np

from .pose import (L_ANKLE, L_ELBOW, L_FOOT, L_HEEL, L_HIP, L_KNEE, L_SHOULDER, L_WRIST, NOSE, R_ANKLE,
                   R_ELBOW, R_FOOT, R_HEEL, R_HIP, R_KNEE, R_SHOULDER, R_WRIST)
from .schemas import SwingEvent as E
from .schemas import VideoMeta

FALLBACK_CONFIDENCE = 0.7   # multiplier when the address is replaced by the top


@dataclass
class Measure:
    value: Optional[float] = None
    confidence: float = 0.0
    key_frame: Optional[int] = None
    reason: Optional[str] = None
    details: dict = field(default_factory=dict)


@dataclass
class Ctx:
    kp: np.ndarray                  # (T, 33, 3) cleaned: x, y pixels + raw visibility
    events: dict
    meta: VideoMeta

    def ev(self, e: E) -> Optional[int]:
        return self.events.get(e)

    def p(self, t: int, j: int) -> np.ndarray:
        return self.kp[t, j, :2]

    def mid(self, t: int, a: int, b: int) -> np.ndarray:
        return (self.kp[t, a, :2] + self.kp[t, b, :2]) / 2

    def vis(self, frames: list[int], joints: list[int]) -> float:
        v = self.kp[np.ix_(frames, joints)][..., 2]
        return float(np.clip(np.nanmean(v), 0, 1)) if v.size else 0.0

    @property
    def torso(self) -> float:
        sh = (self.kp[:, L_SHOULDER, :2] + self.kp[:, R_SHOULDER, :2]) / 2
        hip = (self.kp[:, L_HIP, :2] + self.kp[:, R_HIP, :2]) / 2
        return float(np.nanmedian(np.linalg.norm(sh - hip, axis=1)))

    def stance_width(self, until: Optional[int] = None) -> float:
        end = until or len(self.kp)
        return float(np.nanmedian(np.abs(self.kp[:end, L_ANKLE, 0] - self.kp[:end, R_ANKLE, 0])))

    @property
    def target_dir(self) -> float:
        """Face-on: +1 if the target is towards image right (lead ankle has the larger x)."""
        return float(np.sign(np.nanmedian(self.kp[:, L_ANKLE, 0] - self.kp[:, R_ANKLE, 0])) or 1.0)

    @property
    def facing_dir(self) -> float:
        """DTL: +1 if the golfer faces image right (toes point to larger x than heels)."""
        toes = self.kp[:, [L_FOOT, R_FOOT], 0].mean(axis=1)
        heels = self.kp[:, [L_HEEL, R_HEEL], 0].mean(axis=1)
        return float(np.sign(np.nanmedian(toes - heels)) or 1.0)

    def reference(self) -> tuple[Optional[int], float, Optional[str]]:
        """Address if present, else top (lower confidence)."""
        if self.ev(E.ADDRESS) is not None:
            return self.ev(E.ADDRESS), 1.0, None
        if self.ev(E.TOP) is not None:
            return self.ev(E.TOP), FALLBACK_CONFIDENCE, "Adresse absente de la vidéo : référence = top du backswing"
        return None, 0.0, "Ni adresse ni top détectés"


# ---------- geometry helpers ----------

def joint_angle(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
    """Angle ABC (degrees) at joint b."""
    v1, v2 = np.asarray(a[:2]) - np.asarray(b[:2]), np.asarray(c[:2]) - np.asarray(b[:2])
    norm = np.linalg.norm(v1) * np.linalg.norm(v2)
    if norm == 0:
        raise ValueError("Degenerate angle: coincident points")
    return float(np.degrees(np.arccos(np.clip(np.dot(v1, v2) / norm, -1.0, 1.0))))


def tilt_from_vertical(bottom: np.ndarray, top: np.ndarray, facing: float) -> float:
    """Forward tilt (deg) of segment bottom→top vs vertical; positive = leaning towards `facing`."""
    dx, dy = (top[0] - bottom[0]) * facing, bottom[1] - top[1]   # image y grows downwards
    return float(np.degrees(np.arctan2(dx, dy)))


def tempo_ratio(events: dict) -> float:
    """Backswing duration / downswing duration (target ≈ 3)."""
    backswing = events[E.TOP] - events[E.ADDRESS]
    downswing = events[E.IMPACT] - events[E.TOP]
    if downswing <= 0:
        raise ValueError("Impact must come after top")
    return backswing / downswing


EVENT_NAMES_FR = {E.ADDRESS: "adresse", E.TOE_UP: "takeaway", E.MID_BACKSWING: "mi-montée", E.TOP: "top",
                  E.MID_DOWNSWING: "mi-descente", E.IMPACT: "impact", E.MID_FOLLOW_THROUGH: "mi-traversée",
                  E.FINISH: "finish"}


def _need(c: Ctx, *events: E) -> Optional[Measure]:
    """Return a 'not measurable' Measure listing the missing events, or None if all are present."""
    missing = [EVENT_NAMES_FR[e] for e in events if c.ev(e) is None]
    if missing:
        return Measure(reason=f"Phase(s) non détectée(s) dans la vidéo : {', '.join(missing)}")
    return None


# ---------- criteria ----------

def m_tempo(c: Ctx) -> Measure:
    if not c.meta.real_timing:
        why = "ralenti converti en 30 fps" if c.meta.slowmo_rendered else f"{c.meta.fps:.0f} fps"
        return Measure(reason=f"Timing réel indisponible ({why}) : exporter l'original 240 fps")
    if (miss := _need(c, E.ADDRESS, E.TOP, E.IMPACT)):
        return miss
    return Measure(tempo_ratio(c.events), 0.9, c.ev(E.TOP))


def m_address_posture(c: Ctx) -> Measure:
    a = c.ev(E.ADDRESS)
    if (miss := _need(c, E.ADDRESS)):
        return miss
    tilt = tilt_from_vertical(c.mid(a, L_HIP, R_HIP), c.mid(a, L_SHOULDER, R_SHOULDER), c.facing_dir)
    knee = (joint_angle(c.p(a, L_HIP), c.p(a, L_KNEE), c.p(a, L_ANKLE))
            + joint_angle(c.p(a, R_HIP), c.p(a, R_KNEE), c.p(a, R_ANKLE))) / 2
    conf = c.vis([a], [L_HIP, R_HIP, L_SHOULDER, R_SHOULDER, L_KNEE, R_KNEE])
    return Measure(tilt, conf, a, details={"knee_flex_deg": round(knee, 1)})


def m_stance_width(c: Ctx) -> Measure:
    ref = c.ev(E.ADDRESS) if c.ev(E.ADDRESS) is not None else c.ev(E.IMPACT)
    if (miss := _need(c, E.IMPACT)):
        return miss
    sw = abs(c.p(ref, L_SHOULDER)[0] - c.p(ref, R_SHOULDER)[0])
    value = c.stance_width(until=c.ev(E.IMPACT)) / sw
    conf = c.vis([ref], [L_ANKLE, R_ANKLE, L_SHOULDER, R_SHOULDER])
    reason = None
    if c.ev(E.ADDRESS) is None:
        conf *= FALLBACK_CONFIDENCE
        reason = "Adresse absente : largeur d'épaules mesurée à l'impact"
    return Measure(value, conf, ref, reason)


def m_head_stability(c: Ctx) -> Measure:
    ref, k, reason = c.reference()
    imp = c.ev(E.IMPACT)
    if ref is None or imp is None:
        return Measure(reason=reason or "Impact non détecté")
    nose_x = c.kp[ref:imp + 1, NOSE, 0]
    disp = np.abs(nose_x - nose_x[0])
    t = ref + int(np.argmax(disp))
    value = float(disp.max()) / c.stance_width(until=imp)
    return Measure(value, c.vis([ref, imp], [NOSE]) * k, t, reason)


def m_sway(c: Ctx) -> Measure:
    a, top = c.ev(E.ADDRESS), c.ev(E.TOP)
    if (miss := _need(c, E.ADDRESS, E.TOP)):
        return miss
    shift = (c.mid(top, L_HIP, R_HIP)[0] - c.mid(a, L_HIP, R_HIP)[0]) * -c.target_dir
    return Measure(shift / c.stance_width(until=top), c.vis([a, top], [L_HIP, R_HIP]), top,
                   details={"direction": "positif = bassin qui part vers l'arrière (côté pied arrière)"})


def m_slide(c: Ctx) -> Measure:
    imp = c.ev(E.IMPACT)
    if (miss := _need(c, E.IMPACT)):
        return miss
    past = (c.p(imp, L_HIP)[0] - c.p(imp, L_ANKLE)[0]) * c.target_dir
    return Measure(past / c.stance_width(until=imp), c.vis([imp], [L_HIP, L_ANKLE]), imp,
                   details={"direction": "positif = hanche avant au-delà du pied avant, vers la cible"})


def m_chicken_wing(c: Ctx) -> Measure:
    imp, mft, fin = c.ev(E.IMPACT), c.ev(E.MID_FOLLOW_THROUGH), c.ev(E.FINISH)
    if (miss := _need(c, E.IMPACT)) or (mft is None and (miss := _need(c, E.FINISH))):
        return miss
    end = mft if mft is not None else imp + (fin - imp) // 3
    t = (imp + end) // 2
    value = joint_angle(c.p(t, L_SHOULDER), c.p(t, L_ELBOW), c.p(t, L_WRIST))
    return Measure(value, c.vis([t], [L_SHOULDER, L_ELBOW, L_WRIST]), t)


def m_finish_balance(c: Ctx) -> Measure:
    fin = c.ev(E.FINISH)
    if (miss := _need(c, E.FINISH)):
        return miss
    stance = c.stance_width()
    pelvis = c.mid(fin, L_HIP, R_HIP)
    over_lead = (pelvis[0] - c.p(fin, L_ANKLE)[0]) * c.target_dir / stance
    heel_up = (c.p(fin, R_FOOT)[1] - c.p(fin, R_HEEL)[1]) / c.torso
    hold = c.kp[fin:fin + 15, [L_HIP, R_HIP], :2].mean(axis=1)
    stability = float(np.linalg.norm(hold.std(axis=0)) / c.torso) if len(hold) > 1 else None
    return Measure(over_lead, c.vis([fin], [L_HIP, R_HIP, L_ANKLE, R_HEEL, R_FOOT]), fin, details={
        "direction": "0 = bassin au-dessus du pied avant ; -1 = au-dessus du pied arrière",
        "trail_heel_raised_torso": round(float(heel_up), 3),
        "hold_stability_torso": None if stability is None else round(stability, 3)})


def m_early_extension(c: Ctx) -> Measure:
    ref, k, reason = c.reference()
    imp = c.ev(E.IMPACT)
    if ref is None or imp is None:
        return Measure(reason=reason or "Impact non détecté")
    f = c.facing_dir
    tilt_ref = tilt_from_vertical(c.mid(ref, L_HIP, R_HIP), c.mid(ref, L_SHOULDER, R_SHOULDER), f)
    tilt_imp = tilt_from_vertical(c.mid(imp, L_HIP, R_HIP), c.mid(imp, L_SHOULDER, R_SHOULDER), f)
    hips_toward_ball = (c.mid(imp, L_HIP, R_HIP)[0] - c.mid(ref, L_HIP, R_HIP)[0]) * f / c.torso
    conf = c.vis([ref, imp], [L_HIP, R_HIP, L_SHOULDER, R_SHOULDER]) * k
    return Measure(tilt_ref - tilt_imp, conf, imp, reason, details={
        "tilt_reference_deg": round(tilt_ref, 1), "tilt_impact_deg": round(tilt_imp, 1),
        "hips_toward_ball_torso": round(float(hips_toward_ball), 3)})


def m_trail_elbow(c: Ctx) -> Measure:
    top = c.ev(E.TOP)
    if (miss := _need(c, E.TOP)):
        return miss
    above = (c.p(top, R_SHOULDER)[1] - c.p(top, R_ELBOW)[1]) / c.torso
    return Measure(float(above), c.vis([top], [R_SHOULDER, R_ELBOW]), top,
                   details={"direction": "positif = coude arrière au-dessus de l'épaule arrière"})


def m_takeaway_one_piece(c: Ctx) -> Measure:
    a, tu = c.ev(E.ADDRESS), c.ev(E.TOE_UP)
    if (miss := _need(c, E.ADDRESS, E.TOE_UP)):
        return miss

    def triangle(t):  # angle between shoulder line and lead arm
        return joint_angle(c.p(t, R_SHOULDER), c.p(t, L_SHOULDER), c.p(t, L_WRIST))
    return Measure(abs(triangle(tu) - triangle(a)), 0.5 * c.vis([a, tu], [L_SHOULDER, R_SHOULDER, L_WRIST]), tu)


def _not_implemented(why: str) -> Callable[[Ctx], Measure]:
    return lambda c: Measure(reason=why)


METRICS: dict[str, Callable[[Ctx], Measure]] = {
    "tempo": m_tempo,
    "address_posture": m_address_posture,
    "stance_width": m_stance_width,
    "head_stability": m_head_stability,
    "sway": m_sway,
    "slide": m_slide,
    "takeaway_one_piece": m_takeaway_one_piece,
    "trail_elbow": m_trail_elbow,
    "early_extension": m_early_extension,
    "chicken_wing": m_chicken_wing,
    "finish_balance": m_finish_balance,
    "alignment": _not_implemented("Pas encore implémenté (V1.1)"),
    "turn_at_top": _not_implemented("Pas encore implémenté (V1.1)"),
    "swing_plane": _not_implemented("Nécessite la détection du club (à venir)"),
    "lag": _not_implemented("Nécessite la détection du club (à venir)"),
    "sequence": _not_implemented("Nécessite le timing réel 240 fps (à venir)"),
    "grip": _not_implemented("Jugé par le LLM visuel sur l'image d'adresse (à venir)"),
}


def compute_all(kp: np.ndarray, events: dict, meta: VideoMeta,
                only: Optional[list[str]] = None) -> dict[str, Measure]:
    """Compute the criteria in `only` (default: all), in METRICS order."""
    c = Ctx(kp, events, meta)
    out = {}
    for cid, fn in METRICS.items():
        if only is not None and cid not in only:
            continue
        try:
            out[cid] = fn(c)
        except Exception as e:  # never let one criterion break the analysis
            out[cid] = Measure(reason=f"Erreur de calcul : {type(e).__name__}: {e}")
    return out
