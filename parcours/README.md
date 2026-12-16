# M10 — `parcours` : Parcours patient (ATU → Admission → Hospitalisation → Sortie)

App Django 5.2 LTS intégrée dans `chumea_base`. Gère le parcours complet du patient
depuis l'arrivée aux urgences jusqu'à la sortie d'hospitalisation.

## Modèles (11)

| Modèle | Rôle | Dépendances |
|---|---|---|
| `EpisodeATU` | Épisode d'accueil aux urgences | `patients.Patient` |
| `Triage` | Triage initial (niveau de priorité) | `referentiels.NiveauPriorite` |
| `MotifPEC` | Motif de prise en charge | — |
| `DecisionOrientation` | Décision d'orientation (hospitalisation, bloc…) | `referentiels.Service` |
| `Admission` | Admission (auto-numérotée `ADM-YYYY-NNNNNN`) | `patients.Patient`, `diagnostics.Diagnostic`, `observations.ObservationInstance` (via `Admission.observation_initiale`) |
| `TransmissionATUAdmission` | Trace de la transmission ATU → Admission | — |
| `SituationPatient` | Situation du patient pendant l'admission | — |
| `Lit` | Lit d'hospitalisation | `referentiels.Service`, `Chambre`, `StatutLit` |
| `Hospitalisation` | Séjour d'hospitalisation | `Admission` |
| `AffectationLit` | Affectation d'un lit à une hospitalisation | `Lit` |
| `MouvementPatient` | Mouvement (transfert service/chambre/lit) | — |
| `EtapePEC` | Étape de prise en charge (XOR ATU/Hosp.) | `referentiels.Service` |
| `Sortie` | Sortie (guérison, transfert, décès…) | — |

## Workflows métier

| Action | Méthode | Effet |
|---|---|---|
| Clore un épisode ATU | `EpisodeATU.clore()` | `statut_episode='cloture'`, `date_heure_cloture=now()` |
| Valider une admission | `Admission.valider(utilisateur=None)` | `statut='valide'`, `date_heure_validation=now()`, `id_utilisateur_validateur=utilisateur` |
| Sortir d'hospitalisation | `Hospitalisation.sortir(utilisateur=None)` | `date_heure_sortie=now()`, libère les `AffectationLit` actives |
| Libérer un lit | `AffectationLit.liberer()` | `date_heure_liberation=now()`, `Lit.statut='libre'` (recherche par `statut='libre'` avec fallback `code='LIBRE'`) |
| Terminer une étape | `EtapePEC.terminer()` | `date_heure_fin=now()` |
| Situation finale ? | `SituationPatient.est_finale()` | `True` si `situation ∈ {'sorti','transfere','decede'}` |
| Durée de séjour | `Hospitalisation.duree_sejour` | `timedelta` entrée → sortie (ou maintenant) |
| Séjour actif ? | `Hospitalisation.est_active()` | `True` si `date_heure_sortie is None` |

## Contraintes

- **XOR** `EtapePEC` : `episode_atu` **ou** `hospitalisation` (jamais les deux, jamais aucun) — validé via `core.utils.xor_constraint` dans `clean()`.
- **Unique** : `(service, chambre, numero_lit)` pour `Lit`.
- **Auto-numérotation** : `Admission.numero_admission` au format `ADM-YYYY-NNNNNN` (séquentiel par année, comme `Patient.numero_patient`).
- **Soft delete** : tous les modèles héritent de `BaseModel`.

## Dépendances externes (FK nullables + lazy string)

- `observations.ObservationInstance` (M08) → via `Admission.observation_initiale` (OneToOne portée par M08) — **pas de FK directe sur `Admission`**.
- `diagnostics.Diagnostic` (M11) → `Admission.diagnostic_initial` (nullable, lazy).

## URLs

- Web : `parcours/` (namespace `parcours_web`)
- API : `api/parcours/` (DRF, à venir)

## Import/Export

- `FK_CONFIG` : `patient_numero`, `service_code`, `niveau_priorite_code`, `statut_lit_code`.
- `chambre` **non exposée** (numero non unique globalement → résolution ambiguë).
- **Import CSV limité** :
  - `EpisodeATU`, `Lit` → ✅ fonctionnel.
  - `Admission`, `Hospitalisation`, `Sortie` → ⚠️ dépend de FK UUID (`episode_atu_id`, `admission_id`, `hospitalisation_id`) non connues à l'avance → import via UI recommandé.
  - `AffectationLit` → ⚠️ même problème.
  - `EtapePEC` → ⚠️ XOR vérifié dans `clean()`.

## Tests

```bash
python manage.py test parcours.tests -v 2