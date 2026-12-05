# Données

## Source
- Google Drive : `Mon Drive/Golf` (id dossier `1k3vCpFU8uM44YmLYjyMUYlpvqUQqDalp`).
- Récupération : téléchargement manuel du dossier `raw` (zip) ou `pipeline/drive.py` (compte de service).
- **Aucune vidéo dans git.**

## Organisation sur le Drive
```
Golf/
└── raw/
    ├── face on/{driver,wood,iron}/
    └── down the line/{driver,wood,iron}/
```
Noms de dossiers tolérés (`pipeline/ingest.py`) : vue = `face on`, `face_on`, `fo`… / `down the line`, `dtl`… ;
club = `driver` / `wood`, `bois`, `hybride` / `iron`, `fer`, `fers`. Noms de fichiers libres.

## metadata.csv (généré, `python -m pipeline.cli metadata`)
| Colonne | Origine |
|---|---|
| `video_id` | `<vue>_<club>_<nom du fichier>` |
| `swing_id` | = `video_id` (une vidéo = un swing) |
| `view`, `club` | dossiers |
| `fps`, `n_frames`, `duration_s` | lecture du fichier (PyAV) |
| `capture_time` | tag Apple `creationdate` (heure réelle de tournage), sinon `creation_time` |
| `slowmo_rendered` | ralenti iPhone stocké à < 100 fps → timing réel perdu |
| `handedness`, `player` | défaut `right` / `benjamin` ; modifiables dans le CSV (conservés à la régénération) |

Une vidéo hors de `<vue>/<club>/` est signalée et ignorée.

## Sorties (`data/out/<video_id>/`)
`normalized.mp4`, `pose.npz`, `annotated.mp4`, `keyframes/*.jpg`, `sheet.jpg`, `analysis.json`,
`prompt.md` / `feedback.md` (cf. README).

## Annotation : quoi, quand, avec quoi
Il n'y a **pas** d'étiquette globale « bon / mauvais geste ».

| Annotation | Phase | Volume | Outil |
|---|---|---|---|
| Métadonnées | 0 | toutes | **généré** |
| Images clés des 8 phases | 1 | 30–50 vidéos (validation) | lire le n° d'image dans `annotated.mp4`, noter dans un CSV |
| Points du club (grip, manche, tête) | 1 | 200–500 images, **seulement si GolfPose ne suffit pas** | CVAT |
| Défauts critère par critère (`ok` / `ko` / `na`) | 4 | 50+ swings | tableau `video_id × critère` |

L'annotation critère par critère sert d'abord à **évaluer et calibrer** les règles, puis à **apprendre les seuils**
(cf. `PLAN.md`, phase 4).

## Datasets open source

| Dataset | Contenu | Usage prévu | Licence / point d'attention |
|---|---|---|---|
| **GolfDB** (McNally et al., CVPRW 2019) | 1 400 swings, 8 phases annotées, bbox, club, vue | Valider / remplacer l'heuristique de phases (SwingNet) | Code **CC BY-NC 4.0** (non commercial) : prototype OK, ré-entraîner avant commercialisation |
| **CaddieSet** (Jung et al., CVPRW 2025) | Joints par phase + données balle ; 15 métriques métier | Inspiration métriques ; lien posture ↔ trajectoire | Licence à vérifier (github.com/damilab/CaddieSet) |
| **GolfPose / GolfSwing** (ICPR 2024) | Pose golfeur + club (2D/3D) | Détection du club sans annotation maison | Disponibilité des poids et licence à vérifier |

Modèle de pose : **MediaPipe Pose** (Apache 2.0, compatible usage commercial).
