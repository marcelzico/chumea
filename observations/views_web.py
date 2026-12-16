"""
Vues web M08 — templates Bootstrap 5, contexte conforme au socle.

Conventions socle :
- url_retour = URL RÉSOLUE (via reverse).
- breadcrumb = liste de tuples (label, url résolue ou None).
- url_create, url_update, url_delete, url_detail, url_liste = NOMS d'URL.
"""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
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


# ============================================================
# Helpers breadcrumb
# ============================================================

def _bc_patient(patient):
    return ("Patient", reverse("patients_web:patient_detail", args=[patient.pk]))


def _bc_accueil():
    return ("Accueil", reverse("patients_web:accueil"))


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
    # Délègue la logique métier à l'API
    if request.method == "POST":
        return api_admission_create(request, patient_pk)
    response = api_admission_create(request, patient_pk)
    response.context_data = ctx
    return response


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
        "titre_page": "Saisie de l'observation initiale",
    }
    # La vue API gère le POST + rendu du template
    response = api_observation_saisie(request, pk)
    if hasattr(response, "context_data"):
        response.context_data.update(ctx)
    return response


def observation_detail(request, pk):
    instance = get_object_or_404(
        ObservationInstance.objects.select_related("patient"),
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
            ("Observation initiale", None),
        ],
        "url_liste": "observations_web:patient_observations",
        "url_update": "observations_web:observation_saisie",
        "titre_page": "Observation initiale",
    }
    response = api_observation_detail(request, pk)
    if hasattr(response, "context_data"):
        response.context_data.update(ctx)
    return response


# ============================================================
# Évolution
# ============================================================

def evolution_template_edit(request, pk):
    template = get_object_or_404(
        EvolutionTemplate.objects.select_related("patient"), pk=pk,
    )
    patient = template.patient
    ctx = {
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
    if hasattr(response, "context_data"):
        response.context_data.update(ctx)
    return response


def evolution_instance_create(request, hospitalisation_pk):
    return api_evolution_instance_create(request, hospitalisation_pk)


def evolution_saisie(request, pk):
    instance = get_object_or_404(
        EvolutionInstance.objects.select_related("patient"), pk=pk,
    )
    patient = instance.patient
    ctx = {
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
        "titre_page": "Saisie de l'évolution",
    }
    response = api_evolution_saisie(request, pk)
    if hasattr(response, "context_data"):
        response.context_data.update(ctx)
    return response


def evolution_detail(request, pk):
    instance = get_object_or_404(
        EvolutionInstance.objects.select_related("patient"), pk=pk,
    )
    patient = instance.patient
    ctx = {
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
    if hasattr(response, "context_data"):
        response.context_data.update(ctx)
    return response


# ============================================================
# Gabarits
# ============================================================

def choisir_gabarit_observation(request, service_pk):
    response = api_choisir_gabarit_observation(request, service_pk)
    if hasattr(response, "context_data"):
        response.context_data.update({
            "url_retour": reverse("observations_web:accueil"),
            "breadcrumb": [
                _bc_accueil(),
                ("Choix du gabarit", None),
            ],
            "titre_page": "Choisir un gabarit d'observation",
        })
    return response


def choisir_gabarit_evolution(request, hospitalisation_pk):
    response = api_choisir_gabarit_evolution(request, hospitalisation_pk)
    if hasattr(response, "context_data"):
        response.context_data.update({
            "url_retour": reverse("observations_web:accueil"),
            "breadcrumb": [
                _bc_accueil(),
                ("Choix du gabarit d'évolution", None),
            ],
            "titre_page": "Choisir un gabarit d'évolution",
        })
    return response


# ============================================================
# Liste des observations d'un patient (vue agrégée)
# ============================================================

def patient_observations(request, patient_pk):
    """Vue web agrégée : observations + évolutions d'un patient."""
    patient = get_object_or_404(Patient, pk=patient_pk)
    observations = ObservationInstance.objects.filter(
        patient=patient,
    ).select_related("template", "admission").order_by("-date_heure")
    evolutions = EvolutionInstance.objects.filter(
        patient=patient,
    ).select_related("template", "hospitalisation").order_by("-date_heure")

    return render(request, "observations/patient_observations.html", {
        "patient": patient,
        "observations": observations,
        "evolutions": evolutions,
        "url_retour": reverse("patients_web:patient_detail", args=[patient.pk]),
        "breadcrumb": [
            _bc_accueil(),
            _bc_patient(patient),
            ("Observations & évolutions", None),
        ],
        "url_liste": "observations_web:patient_observations",
        "url_create": "observations_web:admission_create",
        "titre_page": f"Observations — {patient}",
    })


