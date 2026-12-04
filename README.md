# Golf Application — analyse vidéo du swing

Application mobile : l'utilisateur filme son swing (de face et/ou dans l'axe), l'application
mesure des critères biomécaniques et renvoie un feedback priorisé, rédigé par un LLM à partir
des mesures.

**Principe** : la vision par ordinateur *mesure*, le moteur de règles *juge*, le LLM *explique*.

```
Vidéo → normalisation → pose 2D → détection du club → phases du swing
      → métriques → règles (seuils par club) → JSON → LLM → feedback
```

## Documentation
| Doc | Contenu |
|---|---|
| [docs/PLAN.md](docs/PLAN.md) | Plan par phases et statut |
| [docs/CRITERIA.md](docs/CRITERIA.md) | Critères d'analyse, vue requise, faisabilité, variations par club |
| [docs/CAPTURE_PROTOCOL.md](docs/CAPTURE_PROTOCOL.md) | Comment filmer |
| [docs/DATA.md](docs/DATA.md) | Organisation des données, annotation, datasets open source |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Journal des décisions |

## Structure
```
docs/       documentation (toujours à jour, cf. CLAUDE.md)
pipeline/   ingestion, pose, club, phases, métriques, règles
rules/      seuils par type de club (YAML)
feedback/   prompts et appel LLM            (phase 3)
notebooks/  exploration / validation
eval/       jeu de test et scripts d'éval   (phase 4)
data/       gabarits de métadonnées (pas de vidéos dans git)
backend/    API + worker                    (phase 5)
mobile/     application                     (phase 6)
```
