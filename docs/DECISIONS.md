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
- **Statut** : Active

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
- **Statut** : Active

## 2026-12-04 — Documentation toujours à jour
- **Décision** : tout changement de décision met à jour `docs/` dans le même commit (cf. `CLAUDE.md`).
- **Statut** : Active
