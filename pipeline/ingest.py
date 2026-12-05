"""Phase 0 — Inventory videos, build metadata.csv, normalize videos.

No system install needed: metadata via PyAV, ffmpeg via imageio-ffmpeg (both pip packages).

Expected layout (folder names are tolerant, see VIEW_ALIASES / CLUB_ALIASES):
    <raw_root>/<view>/<club>/<any file name>.MOV
"""
from __future__ import annotations

import csv
import shutil
import subprocess
from dataclasses import asdict, fields
from pathlib import Path

from .schemas import ClubType, Handedness, View, VideoMeta

VIDEO_EXTENSIONS = {".mov", ".mp4", ".m4v"}

VIEW_ALIASES = {
    View.FACE_ON: {"face_on", "face on", "faceon", "face-on", "fo", "de face", "face"},
    View.DTL: {"dtl", "down the line", "down_the_line", "down-the-line", "dans l'axe", "axe"},
}
CLUB_ALIASES = {
    ClubType.DRIVER: {"driver", "drive"},
    ClubType.WOOD: {"wood", "woods", "bois", "hybrid", "hybride", "hybrides"},
    ClubType.IRON: {"iron", "irons", "fer", "fers"},
}


def _match(name: str, aliases: dict):
    key = name.strip().lower()
    for value, names in aliases.items():
        if key in names:
            return value
    return None


def ffmpeg_exe() -> str:
    """ffmpeg from the PATH if installed, else the binary shipped with the imageio-ffmpeg pip package."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def probe(video: Path) -> dict:
    """Read fps, frame count, duration and capture time with PyAV (pip-installable, no system ffprobe)."""
    import av
    with av.open(str(video)) as container:
        stream = container.streams.video[0]
        tags = {k.lower(): v for k, v in container.metadata.items()}
        fps = float(stream.average_rate) if stream.average_rate else 0.0
        n_frames = stream.frames or sum(1 for pkt in container.demux(stream) if pkt.size)
        duration = container.duration / 1_000_000 if container.duration else (n_frames / fps if fps else 0.0)
        width, height = stream.width, stream.height
    # iPhone: "full-frame-rate-playback-intent = 0" marks a slow-motion clip. If such a clip is
    # stored at < 100 fps, it was exported with the slow-down baked in (real timing lost).
    slowmo = tags.get("com.apple.quicktime.full-frame-rate-playback-intent") == "0"
    return {
        "fps": round(fps, 3),
        "n_frames": int(n_frames),
        "duration_s": round(duration, 3),
        "width": width, "height": height,
        # Apple's creationdate = real capture time; creation_time can be the export time.
        "capture_time": tags.get("com.apple.quicktime.creationdate") or tags.get("creation_time"),
        "slowmo_rendered": slowmo and fps < 100,
    }


def meta_for_file(video: Path, raw_root: Path, view: View, club: ClubType,
                  handedness: Handedness = Handedness.RIGHT) -> VideoMeta:
    """Build the metadata of one video (used by scan() and by the local app's upload)."""
    p = probe(video)
    video_id = f"{view.value}_{club.value}_{video.stem}"
    return VideoMeta(video_id=video_id, swing_id=video_id, file_name=video.name,
                     path=str(video.relative_to(raw_root)), view=view, club=club, fps=p["fps"],
                     n_frames=p["n_frames"], duration_s=p["duration_s"], capture_time=p["capture_time"],
                     slowmo_rendered=p["slowmo_rendered"], handedness=handedness)


def scan(raw_root: Path) -> tuple[list[VideoMeta], list[str]]:
    """Walk <raw_root>/<view>/<club>/ and return (metadata, warnings)."""
    metas, warnings = [], []
    for video in sorted(p for p in raw_root.rglob("*") if p.suffix.lower() in VIDEO_EXTENSIONS):
        rel = video.relative_to(raw_root)
        if len(rel.parts) != 3:
            warnings.append(f"Ignorée (attendu <vue>/<club>/fichier) : {rel}")
            continue
        view, club = _match(rel.parts[0], VIEW_ALIASES), _match(rel.parts[1], CLUB_ALIASES)
        if view is None or club is None:
            warnings.append(f"Ignorée (vue ou club non reconnu) : {rel}")
            continue
        meta = meta_for_file(video, raw_root, view, club)
        if meta.slowmo_rendered:
            warnings.append(f"Ralenti converti en {meta.fps:.0f} fps (timing réel perdu, tempo non évalué) : {rel}")
        elif meta.fps < 120:
            warnings.append(f"Vidéo à {meta.fps:.0f} fps (< 120) : {rel}")
        metas.append(meta)
    return metas, warnings


CSV_FIELDS = [f.name for f in fields(VideoMeta)]


def write_metadata(metas: list[VideoMeta], csv_path: Path, keep_manual: bool = True) -> None:
    """Write metadata.csv. Manual edits of handedness/player in an existing CSV are preserved."""
    manual = {}
    if keep_manual and csv_path.exists():
        manual = {r["video_id"]: r for r in read_metadata_rows(csv_path)}
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        for m in metas:
            row = {k: (v.value if hasattr(v, "value") else v) for k, v in asdict(m).items()}
            if m.video_id in manual:
                for k in ("handedness", "player"):
                    row[k] = manual[m.video_id].get(k) or row[k]
            w.writerow(row)


def read_metadata_rows(csv_path: Path) -> list[dict]:
    with open(csv_path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_metadata(csv_path: Path) -> list[VideoMeta]:
    metas = []
    for r in read_metadata_rows(csv_path):
        metas.append(VideoMeta(
            video_id=r["video_id"], swing_id=r["swing_id"], file_name=r["file_name"], path=r["path"],
            view=View(r["view"]), club=ClubType(r["club"]), fps=float(r["fps"]), n_frames=int(r["n_frames"]),
            duration_s=float(r["duration_s"]), capture_time=r.get("capture_time") or None,
            slowmo_rendered=r.get("slowmo_rendered") == "True",
            handedness=Handedness(r.get("handedness") or "right"), player=r.get("player") or "benjamin"))
    return metas


def normalize(src: Path, dst: Path, mirror: bool = False, max_height: int = 1280) -> Path:
    """Apply rotation, downscale to max_height (keeps fps), mirror left-handed golfers, drop audio."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    vf = f"scale=-2:'min({max_height},ih)'" + (",hflip" if mirror else "")
    subprocess.run([ffmpeg_exe(), "-v", "error", "-y", "-i", str(src), "-vf", vf, "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(dst)],
                   check=True)
    return dst
