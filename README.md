# Golf Application — analyse vidéo du swing

Application mobile : l'utilisateur filme son swing (de face ou dans l'axe), l'application mesure des
critères biomécaniques et renvoie un feedback priorisé, rédigé par un LLM à partir des mesures.

**Principe** : la vision par ordinateur *mesure*, le moteur de règles *juge*, le LLM *explique et corrige*.

```
Vidéo → normalisation → pose 2D (MediaPipe) → phases du swing → métriques
      → règles (seuils par club) → analysis.json → LLM → feedback.md
```

## Tester (phases 0 → 3)

### 1. Installer (Python 3.12 recommandé)
```bash
git clone https://github.com/Benjco2000/golf-application && cd golf-application
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[llm,app,dev]"
brew install ffmpeg        # ou apt install ffmpeg — ffmpeg/ffprobe doivent être dans le PATH
pytest -q                  # tests unitaires
```

### 2. Récupérer les vidéos
Depuis Google Drive (web) : clic droit sur `Golf/raw` → **Télécharger** → dézipper dans `data/raw/`
pour obtenir `data/raw/face on/iron/IMG_xxxx.MOV`, `data/raw/down the line/driver/…`
(alternative automatisable : `python -m pipeline.cli drive …`, cf. `pipeline/drive.py`).

### 3a. Le plus simple : l'app locale
```bash
streamlit run app/streamlit_app.py      # s'ouvre sur http://localhost:8501
```
Choisir une vidéo de `data/raw` (ou en envoyer une) → **Analyser** → vidéo annotée, images clés, tableau des
critères → coller la clé API dans la barre latérale (OpenAI ou Anthropic) → **Générer le feedback**.

### 3b. En ligne de commande
```bash
python -m pipeline.cli metadata             # phase 0 : data/out/metadata.csv
python -m pipeline.cli analyze              # phases 1+2 : pose, phases, critères
python -m pipeline.cli feedback --dry-run   # phase 3 sans LLM : écrit prompt.md
export OPENAI_API_KEY=...                   # ou ANTHROPIC_API_KEY ; puis feedback réel :
python -m pipeline.cli feedback             # écrit feedback.md (modèle : GOLF_LLM_MODEL pour changer)
# ou tout d'un coup : python -m pipeline.cli all
# une seule vidéo : --only face_on_iron_IMG_7244
```
Ou le notebook `notebooks/01_analyse_swings.py` (Databricks ou VS Code).

### 4. Regarder les résultats — `data/out/<video_id>/`
| Fichier | Contenu |
|---|---|
| `annotated.mp4` | vidéo avec squelette + nom de la phase → **vérifier que la pose et les phases sont justes** |
| `sheet.jpg` | images clés côte à côte (adresse, top, impact, finish) |
| `analysis.json` | phases détectées + résultat de chaque critère (contrat pour le LLM, le backend et l'app) |
| `prompt.md` / `feedback.md` | ce qui est envoyé au LLM / sa réponse |

## Documentation
| Doc | Contenu |
|---|---|
| [docs/PLAN.md](docs/PLAN.md) | Plan par phases et statut |
| [docs/CRITERIA.md](docs/CRITERIA.md) | Critères, vue requise, implémentation, variations par club |
| [docs/CAPTURE_PROTOCOL.md](docs/CAPTURE_PROTOCOL.md) | Comment filmer (et exporter le 240 fps) |
| [docs/DATA.md](docs/DATA.md) | Organisation des données, annotation, datasets open source |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Journal des décisions |

## Structure
```
docs/       documentation (toujours à jour, cf. CLAUDE.md)
pipeline/   ingest, drive, pose, events, metrics, rules, analyze, overlay, feedback, cli
rules/      criteria_catalog.yaml + seuils par club (driver / wood / iron)
feedback/   prompt système du LLM
app/        app locale Streamlit (test du parcours utilisateur)
notebooks/  01_analyse_swings.py
tests/      tests unitaires
eval/       jeu de test et scripts d'éval   (phase 4)
backend/    API + worker                    (phase 5)
mobile/     application                     (phase 6)
```
