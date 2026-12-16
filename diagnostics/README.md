
### `actes/README.md`

```markdown
# M11 — `actes` : Actes (prescriptions, examens, administrations)

App Django 5.2 LTS intégrée dans `chumea_base`. Gère les prescriptions médicamenteuses,
les administrations et les examens complémentaires.

## Modèles (4)

| Modèle | Rôle | Dépendances |
|---|---|---|
| `Prescription` | Prescription (versionnée par patient) | `patients.Patient`, `parcours.EpisodeATU` / `Hospitalisation` (nullable, XOR) |
| `PrescriptionItem` | Item de prescription (médicament, soin…) | — |
| `Administration` | Administration d'un item | `PrescriptionItem` |
| `ExamenPrescription` | Examen complémentaire prescrit | `patients.Patient`, `parcours.EpisodeATU` / `Hospitalisation` (nullable, XOR) |

## Contraintes

- **XOR** `Prescription` : `episode_atu` **ou** `hospitalisation` (jamais les deux, jamais aucun).
- **XOR** `ExamenPrescription` : idem.
- **Unique** : `(patient, version)` pour `Prescription`.
- **Auto-flag** : `PrescriptionItem.administre=True` automatiquement après création d'une `Administration` (`Administration.save()` propage le flag).

## Workflows

| Action | Méthode | Effet |
|---|---|---|
| Administrer | Créer `Administration` | `PrescriptionItem.administre = True` |
| Valider examen | `ExamenPrescription.valider(utilisateur=None)` | `statut='valide'`, `date_validation=now()`, `id_professionnel_validateur=utilisateur` |

## Dépendances externes (FK nullables + lazy string)

- `parcours.EpisodeATU`, `parcours.Hospitalisation` (M10) → FK nullables, lazy string.

## ⚠️ Limitation import/export

Le moteur `resoudre_fk_par_code` du socle (`core/imports.py`) n'accepte que des **classes**
de modèles, pas des lazy strings. Donc :
- `Prescription.episode_atu` et `Prescription.hospitalisation` **ne sont pas importables par CSV**.
- Idem `ExamenPrescription.episode_atu` / `.hospitalisation`.
- **Conséquence** : le `clean()` XOR échoue à l'import CSV (les deux champs sont vides).
- **Contournement** : importer via l'UI web (qui propose les listes déroulantes), ou patcher `core/imports.py` (hors scope socle).
- **`Prescription` / `ExamenPrescription` importables par CSV uniquement si le XOR est satisfait autrement** (non possible en pratique).

Les CSV fournis dans `fixtures/actes/` sont des **exemples de structure** — pas des imports exécutables tels quels.

## URLs

- Web : `actes/` (namespace `actes_web`)
- API : `api/actes/` (DRF, à venir)

## Tests

```bash
python manage.py test actes.tests -v 2