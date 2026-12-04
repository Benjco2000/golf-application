# Critères d'analyse

Vues : **FO** = face-on (de face) · **DTL** = down-the-line (dans l'axe, derrière la ligne de jeu).
Fiabilité attendue : ✅✅ forte · ✅ bonne · ⚠️ approximative · ❌ non mesurable.

## Critères retenus (V1)

| id | Critère | Vue | Phase(s) | Mesure | Fiabilité |
|---|---|---|---|---|---|
| `tempo` | Tempo backswing/downswing (~3:1) | FO ou DTL | adresse→top→impact | ratio des durées | ✅✅ |
| `address_posture` | Posture à l'adresse | DTL | adresse | inclinaison buste, flexion genoux, bras qui pendent | ✅ |
| `stance_ball` | Largeur de stance et position de balle | FO | adresse | écart chevilles / largeur épaules ; balle vs pieds | ✅ |
| `alignment` | Pieds / hanches / épaules parallèles entre eux et à la ligne de jeu | DTL | adresse | angles des segments ; ligne de jeu = axe caméra (protocole) | ✅ (relatif) / ⚠️ (vs cible) |
| `takeaway_one_piece` | Takeaway d'un bloc (triangle bras-épaules) | FO | adresse→mi-montée | déformation du triangle | ✅ |
| `head_stability` | Stabilité de la tête | FO | adresse→impact | déplacement du nez / largeur épaules | ✅ |
| `sway_slide` | Sway (montée) / slide (descente) du bassin | FO | adresse→top→impact | déplacement latéral des hanches | ✅ |
| `trail_elbow` | Coude arrière connecté au top (pas de « flying elbow ») | DTL | top | position coude vs tronc | ✅ |
| `turn_at_top` | Rotation épaules / hanches au top | FO + DTL | top | approximation 2D (raccourcissement des segments) | ⚠️ |
| `swing_plane` | Plan de swing | DTL | mi-montée, top, mi-descente | angle du manche vs plan d'adresse | ⚠️ (club requis) |
| `early_extension` | Maintien des angles (ne pas se relever) | DTL | adresse→impact | angle du buste + ligne des fesses | ✅✅ |
| `sequence` | Séquence : hanches avant épaules avant bras | FO | top→impact | ordre de début de rotation (240 fps requis) | ⚠️ |
| `lag` | Retard (poignets armés en 1re moitié de descente) | FO | mi-descente | angle bras avant / manche | ⚠️ (club requis, 240 fps) |
| `chicken_wing` | Bras avant tendu après impact (pas d'« aile de poulet ») | FO | impact→mi-traversée | angle du coude avant | ✅ |
| `finish_balance` | Équilibre au finish | FO | finish | hanches au-dessus du pied avant, talon arrière levé, bassin face cible, stabilité ≥ 2 s | ✅ (indicateurs) |
| `grip` | Grip neutre (V entre menton et épaule arrière) | FO | adresse | **LLM visuel** sur l'image d'adresse, confiance affichée | ⚠️ |

## Exclus (et pourquoi)
- **Pression du grip** : invisible en vidéo.
- **« 90 % du poids sur le pied avant »** : nécessite une plateforme de force → remplacé par des indicateurs.
- **Tenir jusqu'à l'atterrissage de la balle** : hors cadre → remplacé par « stabilité ≥ 2 s ».
- **Face de club / chemin de club à l'impact, trajectoire de balle** : non fiable en vidéo smartphone.

## Variations par type de club
Les critères sont identiques ; les **valeurs cibles** changent (`rules/<club>.yaml`).
Le club est **choisi par l'utilisateur** à l'upload.

| | Driver | Bois / hybrides | Fers |
|---|---|---|---|
| Position de balle | Talon du pied avant | Légèrement avancée | Centre (fers courts) → avancée (fers longs) |
| Largeur de stance | > épaules | ≈ épaules | ≈ épaules ou moins |
| Inclinaison du buste | Moins penché, épaules inclinées vers l'arrière | Intermédiaire | Plus penché |
| Plan | Plus plat | Intermédiaire | Plus vertical |
| Mains à l'impact | Au niveau de la balle | Légèrement devant | Nettement devant |

Hors périmètre V1 : putting, petit jeu.
