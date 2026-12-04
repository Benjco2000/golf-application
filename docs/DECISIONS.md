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

## 2026-12-04 — Documentation toujours à jour
- **Décision** : tout changement de décision met à jour `docs/` dans le même commit (cf. `CLAUDE.md`).
- **Statut** : Active
