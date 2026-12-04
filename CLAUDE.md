# Instructions pour Claude — golf-application

## Règle n°1 : la documentation suit le code
Toute modification qui change une décision, un critère, un seuil, une structure de données,
un choix technique ou le plan doit **dans le même commit** mettre à jour :
- `docs/PLAN.md` (phases, statut)
- `docs/DECISIONS.md` (nouvelle entrée datée : contexte → décision → conséquences)
- tout autre doc concerné (`docs/CRITERIA.md`, `docs/DATA.md`, `docs/CAPTURE_PROTOCOL.md`)

Si on « change de fusil d'épaule », l'ancienne décision n'est pas effacée : elle est marquée
*Remplacée par …* dans `docs/DECISIONS.md`.

## Conventions
- Langue des docs : français. Code et identifiants : anglais.
- Notebooks Databricks : fichiers `.py` avec séparateurs `# COMMAND ----------`.
- Seuils des règles : uniquement dans `rules/*.yaml`, jamais en dur dans le code.
- Toute sortie de critère respecte le schéma `pipeline/schemas.py` (`CriterionResult`).
- Gauchers : la vidéo est mise en miroir à l'ingestion ; tout le reste du pipeline suppose un droitier.
