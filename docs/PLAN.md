# Plan

Statuts : ⬜ à faire · 🟨 en cours · ✅ fait

Cible : usage personnel d'abord, puis application grand public.

## Phase 0 — Cadrage et données ✅
- ✅ Critères d'analyse définis → `CRITERIA.md`
- ✅ Protocole de prise de vue : 1 vue par vidéo (face ou axe), 240 fps → `CAPTURE_PROTOCOL.md`
- ✅ Structure du dépôt et de la documentation
- ✅ Premières vidéos sur Drive (`Mon Drive/Golf/raw/<vue>/<club>/`, 27 vidéos le 04/12)
- ✅ `metadata.csv` généré automatiquement (`pipeline/ingest.py`, `cli metadata`)
- ✅ Téléchargement Drive par compte de service (`pipeline/drive.py`, non testé faute de compte de service)
- ⬜ Re-déposer les vidéos en **original 240 fps** et **en filmant l'adresse** (cf. `CAPTURE_PROTOCOL.md`)

## Phase 1 — Perception 🟨
- ✅ Normalisation ffmpeg (rotation, 1280 px max, miroir gaucher)
- ✅ Pose 2D MediaPipe (backend Tasks + repli legacy), interpolation des trous, lissage Savitzky-Golay
- ✅ Détection des 8 phases v0 (heuristique sur la trajectoire des mains, gère l'adresse absente)
- ✅ Vidéo annotée + images clés (`overlay.py`)
- ⬜ Valider les phases sur 30–50 vidéos (images clés annotées à la main, cf. `DATA.md`)
- ⬜ Détection des phases v1 : SwingNet (GolfDB) si l'heuristique ne suffit pas
- ⬜ Détection du club : évaluer GolfPose ; sinon YOLO-pose affiné (débloque plan, lag, toe-up exact)

## Phase 2 — Métriques et règles 🟨
- ✅ 11 critères implémentés sur la pose seule, 6 en attente (cf. `CRITERIA.md`)
- ✅ Seuils par club (`rules/*.yaml`), sens des mesures (`rules/criteria_catalog.yaml`)
- ✅ `not_evaluated` explicite (mauvaise vue, phase absente, confiance faible, timing indisponible)
- ⬜ Implémenter `alignment`, `turn_at_top` ; `sequence` dès que des vidéos 240 fps réelles sont dispo

## Phase 3 — Feedback LLM 🟨
- ✅ Le LLM reçoit `analysis.json` enrichi (libellé, mesure, sens de l'écart) + images clés
- ✅ Il explique **comment corriger** chaque écart (consigne, moment du swing, sensation, exercice) ; 2 axes max
- ✅ Garde-fous dans `feedback/system_prompt_fr.md` : pas de mesure inventée, pas de statut contredit
- ✅ Fournisseur au choix : OpenAI (défaut `gpt-6.2-sol`) ou Anthropic (`claude-sonnet-5-5`), `GOLF_LLM_MODEL` pour changer
- ⬜ Premier essai réel avec clé API et relecture des retours
- ⬜ Grip : jugé par le LLM visuel sur l'image d'adresse (nécessite l'adresse filmée)

## Phase 3 bis — App de test locale ✅
- ✅ `app/streamlit_app.py` : choisir/envoyer une vidéo → analyse → vidéo annotée, images clés, critères → feedback
- Sert à tester le parcours utilisateur et le contrat `analysis.json` avant le backend et l'app mobile ;
  ce n'est **pas** l'app finale.

## Phase 4 — Évaluation et calibration ⬜ (continue)
- ⬜ Jeu de test annoté critère par critère (cf. `DATA.md`)
- ⬜ Accord règles / annotateur par critère ; calibration manuelle des seuils
- ⬜ Suivi d'expériences (MLflow)
- ⬜ **Amélioration : seuils appris par un modèle.** Une fois assez de swings annotés (défaut oui/non par critère),
  apprendre les seuils au lieu de les fixer à la main : régression logistique ou arbre de décision par critère
  (interprétables → le seuil appris reste lisible et se reporte dans `rules/*.yaml`), éventuellement par club et
  par niveau. Plus tard, avec des données de balle (cf. CaddieSet), relier les mesures à la trajectoire.

## Phase 5 — Backend ⬜
- ⬜ FastAPI, traitement asynchrone : upload → stockage → worker → résultats
- ⬜ Worker sur Cloud Run ou Modal (GPU à la demande)

## Phase 6 — App mobile ⬜
- ⬜ React Native (Expo) ou Flutter — à décider
- ⬜ Prise de vue guidée, choix du club et de la vue, upload, résultats (vidéo + squelette, image par image), historique
- ⬜ Lire le fichier ralenti **original** (240 fps) depuis la photothèque, jamais la version exportée

## Phase 7 — V2 ⬜
- ⬜ Angles quelconques (pose 3D par lifting)
- ⬜ Classifieur de défauts entraîné sur données annotées
- ⬜ Comparaison avec un swing de référence ; pose sur l'appareil
