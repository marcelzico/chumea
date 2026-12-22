"""
URLs web M08 — observations & évolutions.

Conventions :
- Module intégré au patient : les routes sont préfixées par le patient_pk
  quand elles concernent la liste, sinon par l'instance.
- `app_name = "observations_web"` → reverse("observations_web:xxx").
- Pas de route de création d'Admission/Hospitalisation ici : c'est M10
  (parcours) qui les gère. M08 ne fait que s'y rattacher.
"""
from django.urls import path

from . import views_web as v

app_name = "observations_web"

urlpatterns = [
    # Liste agrégée des observations + évolutions d'un patient
    path(
        "patients/<uuid:patient_pk>/",
        v.patient_observations,
        name="patient_observations",
    ),

    # Observation initiale
    path(
        "observations/<uuid:pk>/",
        v.observation_detail,
        name="observation_detail",
    ),
    path(
        "observations/<uuid:pk>/saisie/",
        v.observation_saisie,
        name="observation_saisie",
    ),

    # # Évolution
    path(
        "evolutions/<uuid:pk>/",
        v.evolution_detail,
        name="evolution_detail",
    ),
    path(
        "evolutions/<uuid:pk>/saisie/",
        v.evolution_saisie,
        name="evolution_saisie",
    ),
    path(
        "evolutions/template/<uuid:pk>/editer/",
        v.evolution_template_edit,
        name="evolution_template_edit",
    ),
]

