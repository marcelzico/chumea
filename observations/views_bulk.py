"""
Vues bulk M08 — export/import de templates (JSON et CSV).

Réutilise les fonctions de `bulk.py` et `core.imports` quand pertinent.
"""
import csv
import json

from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from patients.models import Patient
from referentiels.models import Service

from .bulk import (
    export_gabarit_json,
    export_template_csv,
    export_template_json,
    import_gabarit_json,
    import_template_csv,
    import_template_json,
)
from .models import EvolutionTemplate, ObservationTemplate


# ---------- EXPORT ----------

def export_observation_template_json(request, pk):
    template = get_object_or_404(ObservationTemplate, pk=pk)
    data = export_template_json(template, "observation")
    response = HttpResponse(
        json.dumps(data, indent=2, ensure_ascii=False),
        content_type="application/json",
    )
    response["Content-Disposition"] = f'attachment; filename="{template.nom}.json"'
    return response


def export_observation_template_csv(request, pk):
    template = get_object_or_404(ObservationTemplate, pk=pk)
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{template.nom}.csv"'
    writer = csv.writer(response)
    export_template_csv(template, "observation", writer)
    return response


def export_evolution_template_json(request, pk):
    template = get_object_or_404(EvolutionTemplate, pk=pk)
    data = export_template_json(template, "evolution")
    response = HttpResponse(
        json.dumps(data, indent=2, ensure_ascii=False),
        content_type="application/json",
    )
    response["Content-Disposition"] = f'attachment; filename="{template.nom}.json"'
    return response


def export_evolution_template_csv(request, pk):
    template = get_object_or_404(EvolutionTemplate, pk=pk)
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{template.nom}.csv"'
    writer = csv.writer(response)
    export_template_csv(template, "evolution", writer)
    return response


def export_gabarit_json_view(request, pk):
    from .models import GabaritTemplate
    gabarit = get_object_or_404(GabaritTemplate, pk=pk)
    data = export_gabarit_json(gabarit)
    response = HttpResponse(
        json.dumps(data, indent=2, ensure_ascii=False),
        content_type="application/json",
    )
    response["Content-Disposition"] = f'attachment; filename="gabarit_{gabarit.nom}.json"'
    return response


# ---------- IMPORT ----------

def import_template_view(request):
    """Page d'import : upload JSON ou CSV, choix du service ou patient."""
    services = Service.objects.all()
    patients = Patient.objects.all()

    if request.method == "POST":
        fichier = request.FILES.get("fichier")
        type_ = request.POST.get("type")
        service_id = request.POST.get("service")
        patient_id = request.POST.get("patient")

        if not fichier:
            messages.error(request, "Aucun fichier fourni.")
            return redirect("observations_web:import_template")

        try:
            if fichier.name.endswith(".json"):
                data = json.load(fichier)
                if data.get("type") == "gabarit":
                    gabarit = import_gabarit_json(data)
                    messages.success(request, f"Gabarit « {gabarit.nom} » importé.")
                    return redirect(
                        reverse("admin:observations_gabarittemplate_changelist"),
                    )
                else:
                    service = Service.objects.get(pk=service_id) if service_id else None
                    patient = Patient.objects.get(pk=patient_id) if patient_id else None
                    template = import_template_json(data, service=service, patient=patient)
                    messages.success(request, f"Template « {template.nom} » importé.")
                    return redirect(reverse("admin:index"))

            elif fichier.name.endswith(".csv"):
                service = Service.objects.get(pk=service_id) if service_id else None
                patient = Patient.objects.get(pk=patient_id) if patient_id else None
                templates = import_template_csv(fichier, service=service, patient=patient)
                messages.success(
                    request, f"{len(templates)} template(s) importé(s) depuis le CSV.",
                )
                return redirect(reverse("admin:index"))

            else:
                messages.error(request, "Format non reconnu (JSON ou CSV attendu).")
                return redirect("observations_web:import_template")
        except Exception as e:
            messages.error(request, f"Erreur d'import : {e}")
            return redirect("observations_web:import_template")

    return render(request, "observations/import_template.html", {
        "services": services,
        "patients": patients,
        "url_retour": reverse("observations_web:accueil"),
        "breadcrumb": [("Accueil", reverse("patients_web:accueil")), ("Import", None)],
        "titre_page": "Importer un template",
    })


def create_template_json_inline(request):
    """Création d'un template en collant du JSON dans un textarea."""
    if request.method == "POST":
        try:
            data = json.loads(request.POST["json"])
            service_id = request.POST.get("service")
            patient_id = request.POST.get("patient")
            service = Service.objects.get(pk=service_id) if service_id else None
            patient = Patient.objects.get(pk=patient_id) if patient_id else None
            template = import_template_json(data, service=service, patient=patient)
            messages.success(request, f"Template « {template.nom} » créé.")
            if data.get("type") == "evolution":
                return redirect(
                    "observations_web:evolution_template_edit", pk=template.pk,
                )
            return redirect(reverse("admin:observations_observationtemplate_changelist"))
        except json.JSONDecodeError as e:
            messages.error(request, f"JSON invalide : {e}")
        except Exception as e:
            messages.error(request, f"Erreur : {e}")

    return render(request, "observations/create_template_json.html", {
        "services": Service.objects.all(),
        "patients": Patient.objects.all(),
        "url_retour": reverse("observations_web:accueil"),
        "breadcrumb": [("Accueil", reverse("patients_web:accueil")), ("Créer depuis JSON", None)],
        "titre_page": "Créer un template depuis JSON",
    })

