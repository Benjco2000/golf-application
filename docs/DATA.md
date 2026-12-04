# Données

## Source
- Google Drive : `Mon Drive/Golf` (id dossier `1k3vCpFU8uM44YmLYjyMUYlpvqUQqDalp`).
- Ingestion via l'API Drive (compte de service). **Aucune vidéo dans git.**

## Organisation proposée sur le Drive
```
Golf/
├── raw/
│   ├── face_on/{driver,wood,iron}/
│   └── dtl/{driver,wood,iron}/
└── metadata.csv
```
Gabarit : [`data/metadata_template.csv`](../data/metadata_template.csv).
Une ligne par vidéo ; les deux vues d'un même swing partagent un `swing_id`.

**`metadata.csv` est généré automatiquement** (script d'ingestion, phase 0) — rien à saisir à la main :
- chemin `raw/<vue>/<club>/` → `view`, `club` (**seule contrainte : le bon dossier**)
- noms de fichiers libres (`IMG_1234.MOV` convient) → `file_name`, `video_id` (dérivé du nom + chemin)
- ffprobe sur la vidéo → `date` (creation_time), `fps` réel (alerte si < 240)
- `swing_id` : une vidéo `face_on` et une vidéo `dtl` du même club dont les horodatages diffèrent de ≤ 5 s
  forment un même swing ; sinon la vidéo a son propre `swing_id`
- `club_detail` : vide (non requis en V1, renseignable à la main dans le CSV)
- non déductibles, valeurs par défaut : `handedness=right`, `player=benjamin` (modifiables dans le CSV)

Une vidéo hors de `raw/<vue>/<club>/` est signalée et non ingérée.

## Annotation : quoi, quand, avec quoi

Il n'y a **pas** d'étiquette globale « bon / mauvais geste ».

| Annotation | Phase | Volume | Outil |
|---|---|---|---|
| Métadonnées (vue, club, fps, main, niveau) | 0 | toutes les vidéos | `metadata.csv` **généré** depuis dossiers + ffprobe |
| Images clés des 8 phases | 1 | 30–50 vidéos (validation) | notebook de navigation image par image, ou CVAT |
| Points du club (grip, bas du manche, tête) | 1 | 200–500 images, **seulement si GolfPose ne suffit pas** | CVAT (interpolation vidéo) |
| Défauts critère par critère (`ok` / `ko` / `na`) | 4 | 50+ swings | tableau `swing_id × critère` |

L'annotation critère par critère sert à **évaluer et calibrer** les règles, pas à entraîner un modèle (V1).

## Datasets open source

| Dataset | Contenu | Usage prévu | Licence / point d'attention |
|---|---|---|---|
| **GolfDB** (McNally et al., CVPRW 2019) | 1 400 swings (pros, YouTube), 8 phases annotées, bbox, type de club, vue (FO/DTL), sexe | Entraîner / pré-entraîner la détection de phases (SwingNet) | Code sous **CC BY-NC 4.0** (non commercial). Vérifier les termes des données. OK pour le prototype ; à ré-entraîner sur nos données avant toute commercialisation. |
| **CaddieSet** (Jung et al., CVPRW 2025) | Joints par phase + infos balle ; 15 métriques métier | Inspiration pour les métriques ; comparaison de distributions | Licence à vérifier (github.com/damilab/CaddieSet) |
| **GolfPose / GolfSwing** (ICPR 2024) | Pose golfeur + club (2D/3D), modèles HRNet/ViTPose affinés | Détection du club sans annotation maison | Disponibilité des poids et licence à vérifier |
