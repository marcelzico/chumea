# observations/views_web.py
"""
Vues web M08 — une vue à la fois, testée avant d'ajouter la suivante.

Conventions socle :
- url_retour = URL RÉSOLUE (via reverse).
- breadcrumb = liste de tuples (label, url résolue ou None).
- url_liste, url_create, url_update, url_detail = NOMS d'URL.
- `object` / `patient` = le Patient (cohérent avec patient_detail).
"""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from patients.models import Patient

from .forms import (
    build_instance_forms,
    EvolutionTemplateForm,
)

from .models import (
    EvolutionInstance,
    ObservationInstance,
    ObservationTempsInstance,
    EvolutionTempsInstance,
    EvolutionTemplate
)


# ============================================================
#  Liste agrégée : observations + évolutions d'un patient
# ============================================================

def patient_observations(request, patient_pk):
    """Liste agrégée des observations initiales et évolutions d'un patient."""
    patient = get_object_or_404(Patient, pk=patient_pk)

    observations = (
        ObservationInstance.objects
        .filter(patient=patient)
        .select_related("template", "admission")
        .order_by("-date_heure")
    )
    evolutions = (
        EvolutionInstance.objects
        .filter(patient=patient)
        .select_related("template", "hospitalisation")
        .order_by("-date_heure")
    )

    ctx = {
        "patient": patient,
        "object": patient,
        "observations": observations,
        "evolutions": evolutions,
        "titre_page": f"Observations — {patient}",
        "url_retour": reverse("patients_web:patient_detail", args=[patient.pk]),
        "url_liste": "observations_web:patient_observations",
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Observations & évolutions", None),
        ],
    }
    return render(request, "observations/patient_observations.html", ctx)


# ============================================================
#  Détail d'une observation initiale
# ============================================================

# observations/views_web.py — remplace la vue observation_detail par :

def observation_detail(request, pk):
    """Détail d'une observation initiale (lecture seule)."""
    instance = get_object_or_404(
        ObservationInstance.objects
        .select_related("patient", "template", "admission", "cree_par")
        .prefetch_related(
            "appareils__appareil_template",
            "appareils__temps__temps_template",
            "appareils__temps__signes_cocher__signe_template",
            "appareils__temps__signes_completer__signe_template",
        ),
        pk=pk,
    )
    patient = instance.patient

    ctx = {
        "instance": instance,
        "patient": patient,
        "object": patient,
        "titre_page": f"Observation initiale — {instance.template.nom}",
        "url_retour": reverse(
            "observations_web:patient_observations", args=[patient.pk],
        ),
        "url_liste": "observations_web:patient_observations",
        "url_update": "observations_web:observation_saisie",
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Observations", reverse(
                "observations_web:patient_observations", args=[patient.pk],
            )),
            ("Observation initiale", None),
        ],
    }
    return render(request, "observations/observation_detail.html", ctx)


# ============================================================
#  Saisie d'une observation initiale (GET + POST)
# ============================================================

def observation_saisie(request, pk):
    """
    Saisie des temps/signes d'une observation initiale.
    POST-Redirect-GET vers observation_detail après sauvegarde.
    """
    instance = get_object_or_404(
        ObservationInstance.objects.select_related("patient", "template"),
        pk=pk,
    )
    patient = instance.patient

    data = request.POST if request.method == "POST" else None
    temps_forms = build_instance_forms(
        instance, ObservationTempsInstance, data=data,
    )

    if request.method == "POST":
        all_valid = all(
            tf["observations_form"].is_valid()
            and all(f.is_valid() for _, f in tf["cocher_forms"])
            and all(f.is_valid() for _, f in tf["completer_forms"])
            for tf in temps_forms
        )

        if all_valid:
            for tf in temps_forms:
                temps = tf["temps"]

                # Texte libre du temps
                temps.observations = tf["observations_form"].cleaned_data.get(
                    "observations", "",
                )
                temps.save()

                # Signes à cocher
                for sc, f in tf["cocher_forms"]:
                    sc.present = f.cleaned_data.get("present") or "non_evalue"
                    sc.cree_par = request.user
                    sc.save()

                # Signes à compléter
                for scom, f in tf["completer_forms"]:
                    type_valeur = scom.signe_template.type_valeur
                    field_name = {
                        "texte": "valeur_texte",
                        "nombre": "valeur_nombre",
                        "echelle": "valeur_nombre",
                        "choix": "valeur_choix",
                    }[type_valeur]
                    setattr(scom, field_name, f.cleaned_data.get(field_name))
                    scom.unite = scom.signe_template.unite or ""
                    scom.cree_par = request.user
                    scom.save()

            messages.success(request, "Observation enregistrée.")
            return redirect("observations_web:observation_detail", pk=instance.pk)

        messages.error(
            request,
            "Certaines valeurs sont invalides. Corrige les champs en rouge.",
        )

    ctx = {
        "instance": instance,
        "patient": patient,
        "object": patient,
        "temps_forms": temps_forms,
        "titre_page": f"Saisie — {instance.template.nom}",
        "url_retour": reverse(
            "observations_web:observation_detail", args=[instance.pk],
        ),
        "url_liste": "observations_web:patient_observations",
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Observations", reverse(
                "observations_web:patient_observations", args=[patient.pk],
            )),
            ("Observation initiale", reverse(
                "observations_web:observation_detail", args=[instance.pk],
            )),
            ("Saisie", None),
        ],
    }
    return render(request, "observations/observation_saisie.html", ctx)


# ============================================================
#  Détail d'une évolution
# ============================================================

def evolution_detail(request, pk):
    """Détail d'une évolution (lecture seule)."""
    instance = get_object_or_404(
        EvolutionInstance.objects
        .select_related("patient", "template", "hospitalisation", "cree_par")
        .prefetch_related(
            "appareils__appareil_template",
            "appareils__temps__temps_template",
            "appareils__temps__signes_cocher__signe_template",
            "appareils__temps__signes_completer__signe_template",
        ),
        pk=pk,
    )
    patient = instance.patient

    ctx = {
        "instance": instance,
        "patient": patient,
        "object": patient,
        "titre_page": f"Évolution — {instance.template.nom}",
        "url_retour": reverse(
            "observations_web:patient_observations", args=[patient.pk],
        ),
        "url_liste": "observations_web:patient_observations",
        "url_update": "observations_web:evolution_saisie",
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Observations", reverse(
                "observations_web:patient_observations", args=[patient.pk],
            )),
            ("Évolution", None),
        ],
    }
    return render(request, "observations/evolution_detail.html", ctx)


# ============================================================
#  Saisie d'une évolution (GET + POST)
# ============================================================

def evolution_saisie(request, pk):
    """Saisie des temps/signes d'une évolution. POST-Redirect-GET."""
    instance = get_object_or_404(
        EvolutionInstance.objects.select_related("patient", "template"),
        pk=pk,
    )
    patient = instance.patient

    data = request.POST if request.method == "POST" else None
    temps_forms = build_instance_forms(
        instance, EvolutionTempsInstance, data=data,
    )

    if request.method == "POST":
        all_valid = all(
            tf["observations_form"].is_valid()
            and all(f.is_valid() for _, f in tf["cocher_forms"])
            and all(f.is_valid() for _, f in tf["completer_forms"])
            for tf in temps_forms
        )

        if all_valid:
            for tf in temps_forms:
                temps = tf["temps"]
                temps.observations = tf["observations_form"].cleaned_data.get(
                    "observations", "",
                )
                temps.save()

                for sc, f in tf["cocher_forms"]:
                    sc.present = f.cleaned_data.get("present") or "non_evalue"
                    sc.cree_par = request.user
                    sc.save()

                for scom, f in tf["completer_forms"]:
                    type_valeur = scom.signe_template.type_valeur
                    field_name = {
                        "texte": "valeur_texte",
                        "nombre": "valeur_nombre",
                        "echelle": "valeur_nombre",
                        "choix": "valeur_choix",
                    }[type_valeur]
                    setattr(scom, field_name, f.cleaned_data.get(field_name))
                    scom.unite = scom.signe_template.unite or ""
                    scom.cree_par = request.user
                    scom.save()

            messages.success(request, "Évolution enregistrée.")
            return redirect("observations_web:evolution_detail", pk=instance.pk)

        messages.error(
            request,
            "Certaines valeurs sont invalides. Corrige les champs en rouge.",
        )

    ctx = {
        "instance": instance,
        "patient": patient,
        "object": patient,
        "temps_forms": temps_forms,
        "titre_page": f"Saisie — {instance.template.nom}",
        "url_retour": reverse(
            "observations_web:evolution_detail", args=[instance.pk],
        ),
        "url_liste": "observations_web:patient_observations",
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Observations", reverse(
                "observations_web:patient_observations", args=[patient.pk],
            )),
            ("Évolution", reverse(
                "observations_web:evolution_detail", args=[instance.pk],
            )),
            ("Saisie", None),
        ],
    }
    return render(request, "observations/evolution_saisie.html", ctx)


# ============================================================
#  Édition du template d'évolution (structure)
# ============================================================

def evolution_template_edit(request, pk):
    """
    Édition de la structure d'un EvolutionTemplate (nom, description, version).
    Pour l'instant : formulaire simple sur les champs « méta » du template.
    La gestion fine des appareils/temps/signes viendra dans une étape dédiée.
    """
    template = get_object_or_404(
        EvolutionTemplate.objects.select_related("patient"), pk=pk,
    )
    patient = template.patient

    if request.method == "POST":
        form = EvolutionTemplateForm(request.POST, instance=template)
        if form.is_valid():
            form.save()
            messages.success(request, "Template d'évolution mis à jour.")
            return redirect("observations_web:evolution_template_edit", pk=template.pk)
        messages.error(request, "Corrige les erreurs du formulaire.")
    else:
        form = EvolutionTemplateForm(instance=template)

    ctx = {
        "template": template,
        "patient": patient,
        "object": patient,
        "form": form,
        "titre_page": f"Template d'évolution — {template.nom}",
        "url_retour": reverse(
            "observations_web:patient_observations", args=[patient.pk],
        ),
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Observations", reverse(
                "observations_web:patient_observations", args=[patient.pk],
            )),
            ("Template d'évolution", None),
        ],
    }
    return render(request, "observations/evolution_template_edit.html", ctx)