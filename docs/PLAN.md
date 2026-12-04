# Plan

Statuts : ⬜ à faire · 🟨 en cours · ✅ fait

Cible : usage personnel d'abord, puis application grand public.

## Phase 0 — Cadrage et données 🟨
- ✅ Critères d'analyse définis → `CRITERIA.md`
- ✅ Protocole de prise de vue : 2 vues (face + axe), 240 fps → `CAPTURE_PROTOCOL.md`
- ✅ Structure du dépôt et de la documentation
- ⬜ Premières vidéos sur Drive (`Mon Drive/Golf`), rangées `raw/<vue>/<club>/` et nommées selon la convention
- ⬜ Ingestion Drive → local/stockage (compte de service) + génération automatique de `metadata.csv`

## Phase 1 — Perception ⬜
- ⬜ Normalisation (ffmpeg : rotation, fps, miroir gaucher)
- ⬜ Pose 2D : MediaPipe en baseline ; RTMPose/ViTPose si précision insuffisante ; lissage temporel
- ⬜ Détection des phases (adresse, takeaway, mi-montée, top, mi-descente, impact, mi-traversée, finish)
  - v0 : heuristique sur la vitesse des poignets
  - v1 : SwingNet (pré-entraîné GolfDB, cf. licence dans `DATA.md`), validé sur nos vidéos 240 fps
- ⬜ Détection du club (manche + tête) : évaluer GolfPose ; sinon YOLO-pose affiné sur nos images
- **Livrable** : notebook qui sort la vidéo avec squelette, club et phases en surimpression

## Phase 2 — Métriques et règles ⬜
- ⬜ Une fonction par critère → `CriterionResult` (valeur, seuil, statut, confiance, image)
- ⬜ Seuils par club dans `rules/*.yaml`
- ⬜ Critère non mesurable dans la vue fournie → statut `not_evaluated`

## Phase 3 — Feedback LLM ⬜
- ⬜ Entrée : JSON des résultats + 4 images clés annotées (adresse, top, impact, finish)
- ⬜ Sortie : 1–2 défauts prioritaires, explication, 1 exercice par défaut, points forts
- ⬜ Garde-fou : le LLM ne contredit jamais les métriques ; seul le grip est jugé par le LLM visuel

## Phase 4 — Évaluation ⬜ (continue)
- ⬜ Jeu de test annoté critère par critère (cf. `DATA.md`)
- ⬜ Accord règles / annotateur par critère ; calibration des seuils
- ⬜ Suivi d'expériences (MLflow)

## Phase 5 — Backend ⬜
- ⬜ FastAPI, traitement asynchrone : upload → stockage → worker → résultats
- ⬜ Worker sur Cloud Run ou Modal (GPU à la demande)

## Phase 6 — App mobile ⬜
- ⬜ React Native (Expo) ou Flutter — à décider
- ⬜ Prise de vue guidée, choix du club, upload, résultats (vidéo + squelette, image par image), historique

## Phase 7 — V2 ⬜
- ⬜ Angles quelconques (pose 3D par lifting)
- ⬜ Classifieur de défauts entraîné sur données annotées
- ⬜ Comparaison avec un swing de référence ; pose sur l'appareil
