# Critères d'analyse

Vues : **FO** = face-on (de face) · **DTL** = down-the-line (dans l'axe, derrière la ligne de jeu).
Fiabilité attendue : ✅✅ forte · ✅ bonne · ⚠️ approximative.
Code : `pipeline/metrics.py` (mesure) · `rules/criteria_catalog.yaml` (vue, sens) · `rules/<club>.yaml` (seuils).

## Critères V1

| id | Critère | Vue | Mesure | Fiabilité | Implémenté |
|---|---|---|---|---|---|
| `tempo` | Tempo backswing/downswing (~3:1) | FO, DTL | durées adresse→top / top→impact | ✅✅ | ✅ (exige timing réel ≥ 120 fps et adresse) |
| `address_posture` | Posture à l'adresse | DTL | inclinaison buste (°) ; flexion genoux en détail | ✅ | ✅ (exige adresse) |
| `stance_width` | Largeur de stance | FO | écart chevilles / largeur épaules | ✅ | ✅ |
| `head_stability` | Stabilité de la tête | FO | déplacement latéral max du nez jusqu'à l'impact / stance | ✅ | ✅ |
| `sway` | Sway (montée) | FO | déplacement du bassin vers l'arrière adresse→top / stance | ✅ | ✅ (exige adresse) |
| `slide` | Slide (descente) | FO | hanche avant vs pied avant à l'impact / stance | ✅ | ✅ |
| `takeaway_one_piece` | Takeaway d'un bloc | FO | variation de l'angle épaules-bras adresse→takeaway | ⚠️ | ✅ (exige adresse) |
| `trail_elbow` | Coude arrière au top (pas de « flying elbow ») | DTL | hauteur coude vs épaule arrière au top / buste | ✅ | ✅ |
| `early_extension` | Maintien des angles | DTL | perte d'inclinaison du buste référence→impact (°) ; avancée du bassin en détail | ✅✅ | ✅ |
| `chicken_wing` | Bras avant après impact (pas d'« aile de poulet ») | FO | angle du coude avant juste après l'impact | ✅ | ✅ |
| `finish_balance` | Équilibre au finish | FO | bassin vs pied avant ; talon arrière levé et stabilité en détail | ✅ | ✅ |
| `alignment` | Pieds / hanches / épaules parallèles | DTL | angles des segments à l'adresse | ✅ relatif | ⬜ V1.1 |
| `turn_at_top` | Rotation épaules / hanches au top | FO, DTL | approximation 2D | ⚠️ | ⬜ V1.1 |
| `swing_plane` | Plan de swing | DTL | angle du manche | ⚠️ | ⬜ détection du club |
| `lag` | Retard des poignets | FO | angle bras avant / manche | ⚠️ | ⬜ détection du club |
| `sequence` | Séquence hanches → épaules → bras | FO | ordre de début de rotation | ⚠️ | ⬜ vidéos 240 fps réelles |
| `grip` | Grip neutre | FO | LLM visuel sur l'image d'adresse, confiance affichée | ⚠️ | ⬜ phase 3 |

**Adresse absente de la vidéo** : `head_stability` et `early_extension` prennent le top comme référence
(confiance × 0,7, signalé dans `reason`) ; `stance_width` mesure les épaules à l'impact.
Les critères qui exigent l'adresse passent en `not_evaluated`.

## Exclus (et pourquoi)
- **Pression du grip** : invisible en vidéo.
- **« 90 % du poids sur le pied avant »** : nécessite une plateforme de force → remplacé par des indicateurs.
- **Tenir jusqu'à l'atterrissage de la balle** : hors cadre → stabilité du bassin sur 15 images après le finish.
- **Face de club / chemin de club à l'impact, trajectoire de balle** : non fiable en vidéo smartphone.

## Variations par type de club
Les critères sont identiques ; les **valeurs cibles** changent (`rules/<club>.yaml`).
Le club est donné par le dossier de la vidéo (plus tard : choisi dans l'app).

| | Driver | Bois / hybrides | Fers |
|---|---|---|---|
| Position de balle | Talon du pied avant | Légèrement avancée | Centre (fers courts) → avancée (fers longs) |
| Largeur de stance | > épaules | ≈ épaules | ≈ épaules ou moins |
| Inclinaison du buste | Moins penché | Intermédiaire | Plus penché |
| Plan | Plus plat | Intermédiaire | Plus vertical |
| Mains à l'impact | Au niveau de la balle | Légèrement devant | Nettement devant |

Seuils actuels = valeurs de départ, **à calibrer** (phase 4, puis seuils appris, cf. `PLAN.md`).
Hors périmètre V1 : putting, petit jeu.
