# Journal des décisions

Format : date — titre · Contexte · Décision · Conséquences · Statut (`Active` / `Remplacée par …`).

---

## 2026-12-04 — Approche hybride plutôt que classifieur bon/mauvais ou VLM seul
- **Contexte** : un label global bon/mauvais ne dit pas quoi corriger et demanderait des milliers de vidéos.
  Un VLM seul échantillonne ~1 image/s (la descente dure ~0,25 s) et ne mesure rien de façon reproductible.
- **Décision** : pose 2D + détection du club + phases → métriques → règles → LLM qui rédige le feedback à partir du JSON.
- **Conséquences** : annotations ciblées (phases, club, défauts par critère) au lieu d'un label global.
- **Statut** : Active

## 2026-12-04 — Deux vues standard, 240 fps
- **Contexte** : chaque critère dépend d'une vue ; séquence et lag exigent une haute fréquence.
- **Décision** : face-on + down-the-line, ralenti 240 fps, trépied. Angles quelconques reportés en V2 (3D).
- **Statut** : Active (précisée par « Une vidéo = un swing » : chaque vidéo n'a qu'une vue)

## 2026-12-04 — Type de club = paramètre, choisi par l'utilisateur
- **Décision** : 3 profils (driver, bois/hybrides, fers), seuils dans `rules/*.yaml`. Putting et petit jeu hors V1.
- **Statut** : Active

## 2026-12-04 — Datasets open source pour le prototype
- **Contexte** : GolfDB est sous licence non commerciale ; la cible long terme est grand public.
- **Décision** : utiliser GolfDB / GolfPose pour prototyper ; prévoir un ré-entraînement sur données propres avant commercialisation.
- **Statut** : Active

## 2026-12-04 — metadata.csv généré, pas saisi
- **Contexte** : l'utilisateur ne dépose que des vidéos ; une saisie manuelle serait source d'oublis et d'erreurs.
- **Décision** : le script d'ingestion déduit vue/club du chemin, date/club/swing_id du nom, fps via ffprobe ; main et joueur par défaut.
- **Conséquences** : la convention de rangement et de nommage (`CAPTURE_PROTOCOL.md`, `DATA.md`) devient obligatoire ; fichiers incohérents rejetés.
- **Statut** : Remplacée par « Noms de fichiers libres » (2026-12-04)

## 2026-12-04 — Noms de fichiers libres
- **Contexte** : renommer chaque vidéo est une contrainte inutile (et irréaliste pour le grand public).
- **Décision** : seul le dossier `raw/<vue>/<club>/` est requis. Date et fps viennent de ffprobe ;
  l'appariement face/axe se fait par horodatage (≤ 5 s, même club). `club_detail` abandonné en V1.
- **Conséquences** : dépendance à la date de création des vidéos (à vérifier qu'elle survit à l'upload Drive) ;
  appariement ambigu possible si plusieurs swings en rafale → à surveiller.
- **Statut** : Remplacée par « Une vidéo = un swing » (2026-12-04) pour l'appariement ; les noms libres restent actifs

## 2026-12-04 — Documentation toujours à jour
- **Décision** : tout changement de décision met à jour `docs/` dans le même commit (cf. `CLAUDE.md`).
- **Statut** : Active

## 2026-12-04 — Une vidéo = un swing (pas d'appariement face/axe)
- **Contexte** : le grand public filmera un seul angle à la fois ; l'appariement par horodatage ajoutait de la fragilité.
- **Décision** : `swing_id = video_id`. Chaque vidéo est analysée seule, avec les critères de sa vue.
- **Conséquences** : un swing filmé sous deux angles donne deux analyses distinctes (fusion possible plus tard).
- **Statut** : Active

## 2026-12-04 — Rôle du LLM : expliquer et corriger
- **Contexte** : clarification utilisateur — le LLM part des critères et seuils et dit *comment corriger*.
- **Décision** : le LLM reçoit `analysis.json` enrichi du catalogue (libellé, mesure, sens de l'écart) + images clés ;
  il ne contredit jamais un statut, n'invente aucune mesure, donne 2 axes max (consigne, sensation, exercice).
  Prompt : `feedback/system_prompt_fr.md` ; modèle : variable `GOLF_LLM_MODEL` (défaut Claude Sonnet).
- **Statut** : Active (fournisseur rendu configurable le 2026-12-05, cf. ci-dessous)

## 2026-12-04 — Pose : MediaPipe, backend Tasks avec repli legacy
- **Contexte** : MediaPipe est sous Apache 2.0 (compatible commercial) et tourne aussi sur mobile. L'API Tasks
  télécharge son modèle ; l'API legacy (`mediapipe <= 0.10.18`) l'embarque.
- **Décision** : `pose.py` essaie Tasks (modèle *heavy*), sinon legacy. Format commun : 33 points (x, y en pixels, visibilité).
- **Conséquences** : premiers tests faits avec le backend legacy (modèle *full*) ; résultats Tasks/heavy à comparer.
- **Statut** : Active

## 2026-12-04 — Phases du swing : heuristique v0 sur la trajectoire des mains
- **Décision** : impact = minimum profond de la hauteur des mains avec la vitesse la plus forte ; top = point le plus haut
  avant ; adresse = dernier instant avant que les mains montent (None si la vidéo commence en plein swing) ;
  finish = 95 % de la hauteur max après impact ; mi-phases = mains à mi-hauteur hanches-épaules.
- **Conséquences** : validé visuellement sur 2 vidéos ; à valider sur 30–50 vidéos ; SwingNet en v1 si besoin.
- **Statut** : Active

## 2026-12-04 — Vidéos sans adresse ou au ralenti converti
- **Contexte** : premières vidéos commencées en pleine montée, et ralentis convertis en 30 fps à l'envoi vers Drive.
- **Décision** : (1) sans adresse, `head_stability` et `early_extension` prennent le top comme référence avec
  confiance × 0,7 ; les autres critères dépendant de l'adresse passent en `not_evaluated`. (2) Un ralenti
  converti (tag Apple slow-mo et < 100 fps) est détecté : tempo et séquence non évalués, mesures de position conservées.
- **Conséquences** : protocole de capture mis à jour (filmer l'adresse, exporter l'original).
- **Statut** : Active

## 2026-12-04 — Critère sway_slide scindé, stance_ball renommé
- **Décision** : `sway` (montée, exige l'adresse) et `slide` (impact) sont deux critères ; `stance_ball` devient
  `stance_width` (la position de balle demandera une détection de balle).
- **Statut** : Active

## 2026-12-04 — Seuils appris : amélioration prévue
- **Contexte** : les seuils actuels sont des valeurs de départ fixées à la main.
- **Décision** : phase 4, calibrer à la main sur un jeu annoté, puis apprendre les seuils par critère (modèles
  interprétables) et les reporter dans `rules/*.yaml`.
- **Statut** : Active (à faire)

## 2026-12-05 — LLM : OpenAI ou Anthropic, au choix
- **Contexte** : l'utilisateur dispose d'une clé OpenAI.
- **Décision** : `pipeline/feedback.py` gère les deux fournisseurs avec le même prompt et la même image clé.
  Choix par `GOLF_LLM_PROVIDER` ou automatiquement selon la clé présente. Défauts : `gpt-6.2-sol` (Chat Completions,
  entrée image) et `claude-sonnet-5-5`. Pas de paramètre `temperature` (non supporté par certains modèles récents).
- **Conséquences** : comparer la qualité des retours des deux fournisseurs lors de la relecture (phase 3).
- **Statut** : Active

## 2026-12-05 — App de test locale en Streamlit
- **Contexte** : la ligne de commande ne permet pas de « voir » l'analyse ; l'app mobile est encore loin.
- **Décision** : une app Streamlit locale (`app/streamlit_app.py`) reproduit le parcours utilisateur
  (vidéo → analyse → résultats → feedback) en appelant directement le pipeline.
- **Conséquences** : valide l'ergonomie et le contrat `analysis.json` ; jetable, ne remplace ni le backend (phase 5)
  ni l'app mobile (phase 6).
- **Statut** : Active

## 2026-12-05 — Plus de dépendance système à ffmpeg/ffprobe
- **Contexte** : sur Windows, `ffprobe` absent du PATH → `FileNotFoundError` à l'envoi d'une vidéo.
- **Décision** : métadonnées lues avec **PyAV** (`av`), encodage avec le ffmpeg fourni par **imageio-ffmpeg**
  (ou celui du PATH s'il existe). Tout s'installe avec `pip install -e .`.
- **Conséquences** : installation identique sous Windows, macOS, Linux (et plus tard dans un conteneur backend).
- **Statut** : Active
