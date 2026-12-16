# Module M05 — `antecedents`

Gestion des antécédents médicaux, chirurgicaux, familiaux, maladies chroniques et allergies.

## Dépendances

- Socle `chumea_base` (apps : `core`, `patients`, `utilisateur`)
- Django 5.2 LTS, Python 3.12
- DRF, django-filter, drf-spectacular, SimpleJWT

## Modèles

| Modèle | Description | Champs clés |
|---|---|---|
| `AntecedentMedical` | Antécédents médicaux génériques | patient, contexte, date_periode, traitement_recu, cree_par |
| `AntecedentChirurgical` | Interventions chirurgicales | patient, indication, date_periode, complications, cree_par |
| `AntecedentFamilial` | Antécédents familiaux | patient, rang_fratrie, tares_familiales (JSON), cree_par |
| `MaladieChronique` | Maladies chroniques | patient, pathologie, traitement, medecin_traitant |
| `Allergie` | Allergies | patient, allergene, classification, gravite, statut, cree_par |

**Contrainte d'unicité** : une allergie active `(patient, allergene)` est unique.

## Intégration dans `chumea_final/`

1. Copier `antecedents/` dans `chumea_final/apps/antecedents/`.
2. Copier `templates/antecedents/` dans `chumea_final/templates/antecedents/`.
3. Ajouter `'antecedents'` à `INSTALLED_APPS` (après `patients`).
4. Dans `chumea_final/urls.py`, ajouter :
   ```python
   path('antecedents/', include('antecedents.urls_web', namespace='antecedents_web')),
   path('api/antecedents/', include('antecedents.urls', namespace='antecedents_api')),

