# M08 — observations (Observations & Évolutions)

Module de gestion des observations médicales initiales et des évolutions,
intégré dans le projet `chumea_base` (socle M01–M04).

## Structure

- **Observation initiale** — standard d'un service, partagé par ses patients.
  Matérialisée depuis `ObservationTemplate` à l'admission (M10).
- **Évolution** — personnalisée pour un patient hospitalisé, créée
  depuis `EvolutionTemplate` à chaque saisie.
- **Gabarits** — bibliothèque réutilisable, clonable vers un template
  d'observation ou d'évolution.

## Dépendances

- `core.BaseModel` (UUID, timestamps, soft delete)
- `patients.Patient` (M04)
- `referentiels.Service` (M01)
- `parcours.Admission` / `parcours.Hospitalisation` (M10, **lazy string**)

## Intégration dans le socle

### 1. `chumea_base/settings.py`

```python
INSTALLED_APPS = [
    # ... M01–M04, M06, M07 ...
    "observations",   # ← APRÈS M06 et M07
]

