# Données de Compare 2027
JSON publics lus par l'application. Un push sur `main` valide puis publie sur GitHub Pages.

## Règle principale
Ne lis jamais `v1/programmes.json` en entier (2,8 Mo). Passe par l'outil :
- `python3 tools/programmes_cli.py anciens 5` : candidats vérifiés le moins récemment
- `python3 tools/programmes_cli.py voir <candidat> [theme]` : mesures en texte court
- `python3 tools/programmes_cli.py extraire <candidat> <theme> > case.json` : une case complète
- `python3 tools/programmes_cli.py remplacer <candidat> <theme> case.json` : réécrit cette seule case
- `python3 tools/programmes_cli.py publier AAAA-MM-JJ` : met à jour `publishedAt`

`v1/scenarios.json` (150 Ko) et `v1/fiscalite.json` (240 Ko) : extraits ciblés seulement.

## Avant tout envoi
```
python3 tools/valider.py v1/scenarios.json
python3 tools/valider_fiscalite.py v1/fiscalite.json v1/scenarios.json
python3 tools/valider_programmes.py v1/programmes.json v1/scenarios.json v1/fiscalite.json
```

## Règles
- Chaque mesure : 200 caractères au plus, reformulée, sourcée (https), datée, sans mot évaluatif.
- Même traitement pour tous les candidats. Rien trouvé : `nothingPublished` avec `checkedAt`, jamais d'invention.
- `fiscalite.json` est produit par `tools/generer_fiscalite.py` : modifie le script, pas le JSON.
- Un candidat s'ajoute ou se retire dans les trois fichiers, avec le même `id`.
