"""Local test app — simulates the future mobile flow: video → analysis → feedback.

    streamlit run app/streamlit_app.py

Reads videos from data/raw (<view>/<club>/) or from an upload; writes results to data/out.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline.analyze import analyze_video  # noqa: E402
from pipeline.feedback import DEFAULT_MODELS, generate_feedback  # noqa: E402
from pipeline.ingest import meta_for_file, scan  # noqa: E402
from pipeline.overlay import EVENT_LABELS_FR  # noqa: E402
from pipeline.rules import load_catalog  # noqa: E402
from pipeline.schemas import ClubType, Handedness, SwingEvent, View  # noqa: E402

RAW = Path(os.environ.get("GOLF_RAW", ROOT / "data" / "raw"))
UPLOADS = Path(os.environ.get("GOLF_UPLOADS", ROOT / "data" / "uploads"))
OUT = Path(os.environ.get("GOLF_OUT", ROOT / "data" / "out"))

STATUS = {"fault": ("❌", "À corriger"), "warning": ("🟠", "À surveiller"), "ok": ("✅", "OK"),
          "not_evaluated": ("⚪", "Non évalué")}
VIEW_FR = {View.FACE_ON: "De face", View.DTL: "Dans l'axe"}
CLUB_FR = {ClubType.DRIVER: "Driver", ClubType.WOOD: "Bois / hybride", ClubType.IRON: "Fer"}

st.set_page_config(page_title="Golf — analyse du swing", page_icon="⛳", layout="wide")

# ---------------- sidebar: LLM settings ----------------
with st.sidebar:
    st.header("Feedback LLM")
    provider = st.selectbox("Fournisseur", ["openai", "anthropic"],
                            index=0 if os.environ.get("OPENAI_API_KEY") or not os.environ.get("ANTHROPIC_API_KEY") else 1)
    key_env = "OPENAI_API_KEY" if provider == "openai" else "ANTHROPIC_API_KEY"
    key = st.text_input(f"Clé API ({key_env})", value=os.environ.get(key_env, ""), type="password",
                        help="Gardée en mémoire pour cette session uniquement.")
    if key:
        os.environ[key_env] = key
    model = st.text_input("Modèle", value=os.environ.get("GOLF_LLM_MODEL") or DEFAULT_MODELS[provider])
    st.caption(f"Vidéos : `{RAW}`  \nRésultats : `{OUT}`")


# ---------------- choose a video ----------------
st.title("⛳ Analyse du swing")

source = st.radio("Vidéo", ["Mes vidéos (data/raw)", "Envoyer une vidéo"], horizontal=True)
meta = None
raw_root = RAW

if source.startswith("Mes"):
    metas, warnings = scan(RAW) if RAW.exists() else ([], [f"Dossier introuvable : {RAW}"])
    for w in warnings:
        st.caption(f"⚠️ {w}")
    if not metas:
        st.info("Aucune vidéo trouvée. Dépose tes vidéos dans `data/raw/<vue>/<club>/` ou utilise l'envoi.")
        st.stop()
    labels = {f"{VIEW_FR[m.view]} · {CLUB_FR[m.club]} · {m.file_name}": m for m in metas}
    meta = labels[st.selectbox("Choisir", list(labels))]
else:
    c1, c2, c3 = st.columns(3)
    view = c1.selectbox("Angle", list(View), format_func=VIEW_FR.get)
    club = c2.selectbox("Club", list(ClubType), format_func=CLUB_FR.get)
    hand = c3.selectbox("Main", list(Handedness), format_func=lambda h: "Droitier" if h == Handedness.RIGHT else "Gaucher")
    up = st.file_uploader("Vidéo du swing", type=["mov", "mp4", "m4v"])
    if up is None:
        st.stop()
    dest = UPLOADS / view.value / club.value / up.name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists() or dest.stat().st_size != up.size:
        dest.write_bytes(up.getbuffer())
    raw_root = UPLOADS
    meta = meta_for_file(dest, UPLOADS, view, club, hand)

if meta.slowmo_rendered:
    st.warning("Ralenti converti en 30 fps : le timing réel est perdu (tempo non évalué). "
               "Envoie l'original 240 fps pour une analyse complète.")

out_dir = OUT / meta.video_id
if not (out_dir / "analysis.json").exists():
    if not st.button("Analyser", type="primary"):
        st.stop()
    with st.spinner("Analyse en cours (pose, phases, critères)… ~1 min"):
        analyze_video(meta, raw_root, OUT)
elif st.button("Recalculer les critères", help="Réutilise la pose déjà calculée : utile après un changement de seuils"):
    with st.spinner("Recalcul…"):
        analyze_video(meta, raw_root, OUT, reuse_pose=True)

analysis = json.loads((out_dir / "analysis.json").read_text(encoding="utf-8"))
catalog = load_catalog()

# ---------------- results ----------------
left, right = st.columns([3, 2])
with left:
    st.subheader("Vidéo annotée")
    st.video(str(out_dir / "annotated.mp4"))
    phases = {EVENT_LABELS_FR[SwingEvent(e)]: f for e, f in analysis["events"].items()}
    st.caption("Phases détectées (n° d'image) : "
               + " · ".join(f"{k} {'—' if v is None else v}" for k, v in phases.items()))
with right:
    st.subheader("Résumé")
    counts = pd.Series([r["status"] for r in analysis["results"]]).value_counts()
    cols = st.columns(4)
    for col, s in zip(cols, ["fault", "warning", "ok", "not_evaluated"]):
        col.metric(f"{STATUS[s][0]} {STATUS[s][1]}", int(counts.get(s, 0)))
    st.caption(f"Pose détectée sur {analysis['pose_detection_rate']:.0%} des images · "
               f"{analysis['meta']['fps']:.0f} fps · {analysis['meta']['n_frames']} images")

if (out_dir / "sheet.jpg").exists():
    st.subheader("Images clés")
    st.image(str(out_dir / "sheet.jpg"), width="stretch")

st.subheader("Critères")
order = {"fault": 0, "warning": 1, "ok": 2, "not_evaluated": 3}
rows = []
for r in sorted(analysis["results"], key=lambda r: order[r["status"]]):
    c = catalog.get(r["criterion_id"], {})
    ev = r["status"] != "not_evaluated"
    rows.append({
        "": STATUS[r["status"]][0],
        "Critère": c.get("label", r["criterion_id"]),
        "Valeur": f"{r['value']:.2f} {r['unit'] or ''}" if ev and r["value"] is not None else "",
        "Cible": r["target"] or "" if ev else "",
        "Confiance": f"{r['confidence']:.0%}" if ev else "",
        "Commentaire": (c.get(r["details"].get("deviation", ""), "") if ev else "") or (r["reason"] or ""),
    })
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

with st.expander("analysis.json"):
    st.json(analysis)

# ---------------- feedback ----------------
st.subheader("Feedback du coach")
fb = out_dir / "feedback.md"
c1, c2 = st.columns([1, 1])
gen = c1.button("Générer le feedback" if not fb.exists() else "Régénérer le feedback")
show_prompt = c2.button("Voir le prompt envoyé")
if gen:
    if not os.environ.get(key_env):
        st.error(f"Renseigne la clé API ({key_env}) dans la barre latérale.")
    else:
        with st.spinner(f"Rédaction du feedback ({model})…"):
            try:
                generate_feedback(out_dir, provider=provider, model=model)
            except Exception as e:
                st.error(f"Échec de l'appel LLM : {type(e).__name__}: {e}")
if fb.exists():
    st.markdown(fb.read_text(encoding="utf-8"))
if show_prompt:
    st.code(generate_feedback(out_dir, dry_run=True).read_text(encoding="utf-8"), language="markdown")
