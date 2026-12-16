
### `README_M10_M11.md` (racine — intégration + commandes)

```markdown
# Intégration M10 (parcours) + M11 (diagnostics, actes)

Ce document récapitule les modifications à apporter au socle `chumea_base` pour
intégrer les 3 nouvelles apps.

## 1. Modifications socle (3 fichiers)

### `chumea_base/settings.py`

Ajouter dans `INSTALLED_APPS` **après** `mesures` (M09) :

```python
INSTALLED_APPS = [
    # ... socle ...
    'mesures',       # M09
    'parcours',      # M10 (avant actes, qui en dépend)
    'diagnostics',   # M11-partie 2
    'actes',         # M11-partie 1
    'rest_framework',
]
