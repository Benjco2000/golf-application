"""Command line entry point.

    python -m pipeline.cli metadata --raw data/raw --out data/out
    python -m pipeline.cli analyze  --raw data/raw --out data/out [--only <video_id>]
    python -m pipeline.cli feedback --out data/out [--only <video_id>] [--dry-run] [--provider openai]
    python -m pipeline.cli all      --raw data/raw --out data/out [--dry-run]
    python -m pipeline.cli drive    --folder-id <id> --raw data/raw --credentials sa.json
"""
from __future__ import annotations

import argparse
from pathlib import Path

ICONS = {"ok": "✅", "warning": "🟠", "fault": "❌", "not_evaluated": "·"}


def cmd_metadata(args) -> None:
    from .ingest import scan, write_metadata
    metas, warnings = scan(args.raw)
    write_metadata(metas, args.out / "metadata.csv")
    for w in warnings:
        print("⚠️ ", w)
    print(f"{len(metas)} vidéo(s) → {args.out / 'metadata.csv'}")


def cmd_analyze(args) -> None:
    from .analyze import analyze_video
    from .ingest import read_metadata
    csv = args.out / "metadata.csv"
    if not csv.exists():
        cmd_metadata(args)
    metas = [m for m in read_metadata(csv) if not args.only or m.video_id in args.only]
    for i, m in enumerate(metas, 1):
        print(f"\n[{i}/{len(metas)}] {m.video_id} ({m.view.value}, {m.club.value})")
        try:
            a = analyze_video(m, args.raw, args.out, pose_backend=args.pose_backend, pose_variant=args.pose_variant)
        except Exception as e:
            print(f"  ❌ échec : {type(e).__name__}: {e}")
            continue
        found = {e.value: f for e, f in a.events.items() if f is not None}
        print(f"  pose détectée sur {a.pose_detection_rate:.0%} des images ; phases : {found}")
        for r in a.results:
            val = "" if r.value is None or r.status.value == "not_evaluated" else f"{r.value} (cible {r.target})"
            print(f"  {ICONS[r.status.value]} {r.criterion_id:20s} {val} {'— ' + r.reason if r.reason else ''}")


def cmd_feedback(args) -> None:
    from .feedback import generate_feedback
    dirs = sorted(d for d in args.out.iterdir() if (d / "analysis.json").exists())
    for d in dirs:
        if args.only and d.name not in args.only:
            continue
        out = generate_feedback(d, provider=getattr(args, "provider", None), dry_run=args.dry_run)
        print(f"{d.name} → {out}")


def cmd_drive(args) -> None:
    from .drive import download_folder
    files = download_folder(args.folder_id, args.raw, args.credentials)
    print(f"{len(files)} fichier(s) téléchargé(s) dans {args.raw}")


def main() -> None:
    p = argparse.ArgumentParser(prog="pipeline")
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp, raw=True):
        if raw:
            sp.add_argument("--raw", type=Path, default=Path("data/raw"))
        sp.add_argument("--out", type=Path, default=Path("data/out"))
        sp.add_argument("--only", nargs="*", help="video_id(s) à traiter")

    sp = sub.add_parser("metadata"); common(sp); sp.set_defaults(fn=cmd_metadata)
    for name, fn in (("analyze", cmd_analyze), ("all", None)):
        sp = sub.add_parser(name); common(sp)
        sp.add_argument("--pose-backend", default="auto", choices=["auto", "tasks", "legacy"])
        sp.add_argument("--pose-variant", default="heavy", choices=["lite", "full", "heavy"])
        if name == "all":
            sp.add_argument("--dry-run", action="store_true")
        sp.set_defaults(fn=fn)
    sp = sub.add_parser("feedback"); common(sp, raw=False)
    sp.add_argument("--dry-run", action="store_true", help="écrit prompt.md sans appeler le LLM")
    sp.add_argument("--provider", choices=["openai", "anthropic"], help="défaut : selon la clé API présente")
    sp.set_defaults(fn=cmd_feedback)
    sp = sub.add_parser("drive")
    sp.add_argument("--folder-id", required=True)
    sp.add_argument("--raw", type=Path, default=Path("data/raw"))
    sp.add_argument("--credentials", type=Path, required=True)
    sp.set_defaults(fn=cmd_drive)

    args = p.parse_args()
    if args.cmd == "all":
        cmd_metadata(args); cmd_analyze(args); cmd_feedback(args)
    else:
        args.fn(args)


if __name__ == "__main__":
    main()
