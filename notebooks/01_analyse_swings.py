# Databricks notebook source
# MAGIC %md
# MAGIC # Analyse des swings — phases 0 à 3
# MAGIC Ce notebook enchaîne : inventaire des vidéos (`metadata.csv`) → pose + phases + critères → feedback LLM.
# MAGIC Il marche sous Databricks **et** en local (VS Code / Jupyter : les cellules `# %%` sont reconnues).
# MAGIC
# MAGIC Prérequis : le dépôt installé (`pip install -e ".[llm]"`) et les vidéos dans `RAW` avec la structure
# MAGIC `<vue>/<club>/<fichier>` (ex. `face on/iron/IMG_7244.MOV`).

# COMMAND ----------
# %% Configuration
from pathlib import Path

RAW = Path("data/raw")            # dossier contenant "face on/" et "down the line/"
OUT = Path("data/out")            # résultats
DRY_RUN_LLM = True                # True : écrit seulement le prompt ; False : appelle le LLM (ANTHROPIC_API_KEY)

# COMMAND ----------
# %% Phase 0 — inventaire et metadata.csv
from pipeline.ingest import scan, write_metadata

metas, warnings = scan(RAW)
write_metadata(metas, OUT / "metadata.csv")
for w in warnings:
    print("⚠️", w)
print(f"{len(metas)} vidéo(s)")

import pandas as pd
pd.read_csv(OUT / "metadata.csv")

# COMMAND ----------
# %% Phases 1 + 2 — pose, phases du swing, critères
from pipeline.analyze import analyze_video

analyses = {}
for m in metas:
    print("→", m.video_id)
    analyses[m.video_id] = analyze_video(m, RAW, OUT)

rows = [{"video": vid, "critere": r.criterion_id, "statut": r.status.value, "valeur": r.value,
         "cible": r.target, "confiance": r.confidence, "raison": r.reason}
        for vid, a in analyses.items() for r in a.results]
results = pd.DataFrame(rows)
results.pivot_table(index="critere", columns="video", values="statut", aggfunc="first")

# COMMAND ----------
# %% Visualiser les images clés d'une vidéo
from IPython.display import Image, display

VIDEO_ID = next(iter(analyses))   # changer pour une autre vidéo
display(Image(filename=str(OUT / VIDEO_ID / "sheet.jpg")))
results[results.video == VIDEO_ID]

# COMMAND ----------
# %% Phase 3 — feedback LLM
from pipeline.feedback import generate_feedback

for vid in analyses:
    out = generate_feedback(OUT / vid, dry_run=DRY_RUN_LLM)
    print(vid, "→", out)

print((OUT / VIDEO_ID / ("prompt.md" if DRY_RUN_LLM else "feedback.md")).read_text()[:3000])
