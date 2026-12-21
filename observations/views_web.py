"""
Vues web M08 — templates Bootstrap 5, contexte conforme au socle.

Conventions socle :
- url_retour = URL RÉSOLUE (via reverse).
- breadcrumb = liste de tuples (label, url résolue ou None).
- url_create, url_update, url_delete, url_detail, url_liste = NOMS d'URL.

Corrections :
- `_merge_context()` remplace `response.context_data.update(ctx)` : ne
  plante pas si la vue API renvoie un HttpResponse ou une redirection.
- `get_observations_context(patient)` : helper public pour l'onglet
  Observations de patient_detail (module patient).
- `url_retour` des vues gabarit corrigé (patients_web:accueil).
"""
from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.response import TemplateResponse
from django.urls import reverse

from patients.models import Patient

from .models import (
    EvolutionInstance,
    EvolutionTemplate,
    ObservationInstance,
    ObservationTemplate,
)
from .views import (
    admission_create as api_admission_create,
    choisir_gabarit_evolution as api_choisir_gabarit_evolution,
    choisir_gabarit_observation as api_choisir_gabarit_observation,
    evolution_detail as api_evolution_detail,
    evolution_instance_create as api_evolution_instance_create,
    evolution_saisie as api_evolution_saisie,
    evolution_template_edit as api_evolution_template_edit,
    observation_detail as api_observation_detail,
    observation_saisie as api_observation_saisie,
)

from .services import get_observations_context

# ============================================================
# Helpers
# ============================================================

def _bc_accueil():
    """Premier maillon du breadcrumb : Accueil."""
    return ("Accueil", reverse("patients_web:accueil"))


def _bc_patient(patient):
    """Maillon Patient du breadcrumb."""
    return ("Patient", reverse("patients_web:patient_detail", args=[patient.pk]))


def _merge_context(response, ctx):
    """
    Fusionne `ctx` dans le contexte d'un TemplateResponse.
    Ne fait rien si la réponse n'est pas un TemplateResponse (redirection,
    HttpResponse, etc.) — évite l'AttributeError sur `.context_data`.
    """
    if isinstance(response, TemplateResponse) and response.context_data is not None:
        response.context_data.update(ctx)
    return response


# ============================================================
# Admission → observation initiale
# ============================================================

def admission_create(request, patient_pk):
    patient = get_object_or_404(Patient, pk=patient_pk)
    ctx = {
        "patient": patient,
        "url_retour": reverse("patients_web:patient_detail", args=[patient.pk]),
        "breadcrumb": [
            _bc_accueil(),
            _bc_patient(patient),
            ("Nouvelle admission", None),
        ],
        "url_liste": "observations_web:patient_observations",
        "url_create": "observations_web:admission_create",
        "titre_page": f"Nouvelle admission — {patient}",
    }
    response = api_admission_create(request, patient_pk)
    return _merge_context(response, ctx)


# ============================================================
# Saisie / détail observation
# ============================================================

def observation_saisie(request, pk):
    instance = get_object_or_404(
        ObservationInstance.objects.select_related("patient", "admission"),
        pk=pk,
    )
    patient = instance.patient
    ctx = {
        "patient": patient,
        "url_retour": reverse(
            "observations_web:patient_observations", args=[patient.pk],
        ),
        "breadcrumb": [
            _bc_accueil(),
            _bc_patient(patient),
            ("Observation initiale", reverse(
                "observations_web:observation_detail", args=[instance.pk],
            )),
            ("Saisie", None),
        ],
        "url_liste": "observations_web:patient_observations",
        "url_detail": "observations_web:observation_detail",
        "url_update": "observations_web:observation_saisie",
        "titre_page": "Saisie de l'observation initiale",
    }
    response = api_observation_saisie(request, pk)
    return _merge_context(response, ctx)


def observation_detail(request, pk):
    instance = get_object_or_404(
        ObservationInstance.objects.select_related("patient"),
        pk=pk,
    )
    patient = instance.patient
    ctx = {
        "patient": patient,
        "instance": instance,
        "url_retour": reverse(
            "observations_web:patient_observations", args=[patient.pk],
        ),
        "breadcrumb": [
            _bc_accueil(),
            _bc_patient(patient),
            ("Observation initiale", None),
        ],
        "url_liste": "observations_web:patient_observations",
        "url_update": "observations_web:observation_saisie",
        "titre_page": "Observation initiale",
    }
    response = api_observation_detail(request, pk)
    return _merge_context(response, ctx)


# ============================================================
# Évolution
# ============================================================

def evolution_template_edit(request, pk):
    template = get_object_or_404(
        EvolutionTemplate.objects.select_related("patient"), pk=pk,
    )
    patient = template.patient
    ctx = {
        "patient": patient,
        "template": template,
        "url_retour": reverse(
            "observations_web:patient_observations", args=[patient.pk],
        ),
        "breadcrumb": [
            _bc_accueil(),
            _bc_patient(patient),
            ("Template d'évolution", None),
        ],
        "url_liste": "observations_web:patient_observations",
        "titre_page": f"Template d'évolution — {patient}",
    }
    response = api_evolution_template_edit(request, pk)
    return _merge_context(response, ctx)


def evolution_instance_create(request, hospitalisation_pk):
    """
    Création d'une évolution pour une hospitalisation donnée.
    Le contexte est déduit de l'hospitalisation si l'API expose la réponse
    en TemplateResponse.
    """
    ctx = {
        "url_retour": reverse("patients_web:accueil"),
        "breadcrumb": [
            _bc_accueil(),
            ("Nouvelle évolution", None),
        ],
        "url_liste": "observations_web:patient_observations",
        "titre_page": "Nouvelle évolution",
    }
    response = api_evolution_instance_create(request, hospitalisation_pk)
    # Récupère le patient depuis l'hospitalisation pour enrichir le contexte
    # si la vue API a chargé l'hospitalisation dans response.context_data.
    if isinstance(response, TemplateResponse) and response.context_data:
        hosp = response.context_data.get("hospitalisation")
        patient = getattr(hosp, "patient", None) if hosp else None
        if patient:
            ctx["patient"] = patient
            ctx["url_retour"] = reverse(
                "observations_web:patient_observations", args=[patient.pk],
            )
            ctx["breadcrumb"] = [
                _bc_accueil(),
                _bc_patient(patient),
                ("Nouvelle évolution", None),
            ]
    return _merge_context(response, ctx)


def evolution_saisie(request, pk):
    instance = get_object_or_404(
        EvolutionInstance.objects.select_related("patient"), pk=pk,
    )
    patient = instance.patient
    ctx = {
        "patient": patient,
        "instance": instance,
        "url_retour": reverse(
            "observations_web:patient_observations", args=[patient.pk],
        ),
        "breadcrumb": [
            _bc_accueil(),
            _bc_patient(patient),
            ("Évolution", reverse(
                "observations_web:evolution_detail", args=[instance.pk],
            )),
            ("Saisie", None),
        ],
        "url_liste": "observations_web:patient_observations",
        "url_detail": "observations_web:evolution_detail",
        "url_update": "observations_web:evolution_saisie",
        "titre_page": "Saisie de l'évolution",
    }
    response = api_evolution_saisie(request, pk)
    return _merge_context(response, ctx)


def evolution_detail(request, pk):
    instance = get_object_or_404(
        EvolutionInstance.objects.select_related("patient"), pk=pk,
    )
    patient = instance.patient
    ctx = {
        "patient": patient,
        "instance": instance,
        "url_retour": reverse(
            "observations_web:patient_observations", args=[patient.pk],
        ),
        "breadcrumb": [
            _bc_accueil(),
            _bc_patient(patient),
            ("Évolution", None),
        ],
        "url_liste": "observations_web:patient_observations",
        "url_update": "observations_web:evolution_saisie",
        "titre_page": "Évolution",
    }
    response = api_evolution_detail(request, pk)
    return _merge_context(response, ctx)


# ============================================================
# Gabarits
# ============================================================

def choisir_gabarit_observation(request, service_pk):
    ctx = {
        "url_retour": reverse("patients_web:accueil"),
        "breadcrumb": [
            _bc_accueil(),
            ("Choix du gabarit", None),
        ],
        "titre_page": "Choisir un gabarit d'observation",
    }
    response = api_choisir_gabarit_observation(request, service_pk)
    return _merge_context(response, ctx)


def choisir_gabarit_evolution(request, hospitalisation_pk):
    ctx = {
        "url_retour": reverse("patients_web:accueil"),
        "breadcrumb": [
            _bc_accueil(),
            ("Choix du gabarit d'évolution", None),
        ],
        "titre_page": "Choisir un gabarit d'évolution",
    }
    response = api_choisir_gabarit_evolution(request, hospitalisation_pk)
    return _merge_context(response, ctx)


# ============================================================
# Liste des observations d'un patient (vue agrégée)
# ============================================================

def patient_observations(request, patient_pk):
    """Vue web agrégée : observations + évolutions d'un patient."""
    patient = get_object_or_404(Patient, pk=patient_pk)
    ctx = {
        "patient": patient,
        "url_retour": reverse("patients_web:patient_detail", args=[patient.pk]),
        "breadcrumb": [
            _bc_accueil(),
            _bc_patient(patient),
            ("Observations & évolutions", None),
        ],
        "url_liste": "observations_web:patient_observations",
        "url_create": "observations_web:admission_create",
        "titre_page": f"Observations — {patient}",
    }
    ctx.update(get_observations_context(patient))
    return render(request, "observations/patient_observations.html", ctx)


