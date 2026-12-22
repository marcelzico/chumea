"""
Services métier M08 — matérialisation, sauvegarde, clonage.

Générique : fonctionne pour ObservationInstance ET EvolutionInstance.
"""
from django.utils import timezone

from .forms import build_signe_completer_form
from .models import EvolutionInstance, ObservationInstance


# ============================================================
# MATÉRIALISATION (template → instance)
# ============================================================

def materialiser_instance(instance, template, models_map):
    """
    Crée l'arborescence d'instances à partir d'un template.
    models_map : dict {appareil_instance, temps_instance,
                       signe_cocher_instance, signe_completer_instance}
    """
    for app_t in template.appareils.all().order_by("ordre"):
        app_i = models_map["appareil_instance"].objects.create(
            instance=instance,
            appareil_template=app_t,
            ordre=app_t.ordre,
        )
        for temps_t in app_t.temps.all().order_by("ordre"):
            temps_i = models_map["temps_instance"].objects.create(
                appareil_instance=app_i,
                temps_template=temps_t,
                ordre=temps_t.ordre,
            )
            for sc_t in temps_t.signes_cocher.all():
                models_map["signe_cocher_instance"].objects.create(
                    temps_instance=temps_i,
                    signe_template=sc_t,
                )
            for scom_t in temps_t.signes_completer.all():
                models_map["signe_completer_instance"].objects.create(
                    temps_instance=temps_i,
                    signe_template=scom_t,
                )


# ============================================================
# SAUVEGARDE (saisie → instance)
# ============================================================

def sauvegarder_instance(instance, data, user=None):
    """
    Sauvegarde les valeurs saisies.

    `user` (optionnel) : si fourni et authentifié, renseigne `cree_par`
    sur l'instance racine ET sur toutes les sous-instances modifiées
    (convention socle 18).
    """
    user_ok = user is not None and getattr(user, "is_authenticated", False)

    for app_i in instance.appareils.all():
        for temps_i in app_i.temps.all():
            key = f"temps_{temps_i.id}-observations"
            if key in data:
                temps_i.observations = data[key]
                if user_ok:
                    pass  # AbstractTempsInstance n'a pas cree_par
                temps_i.save()

            for sc in temps_i.signes_cocher.all():
                key = f"cocher_{sc.id}-present"
                if key in data:
                    sc.present = data[key]
                    if user_ok:
                        sc.cree_par = user
                    sc.save()

            for scom in temps_i.signes_completer.all():
                f = build_signe_completer_form(
                    scom.signe_template, instance=scom,
                    data=data, prefix=f"completer_{scom.id}",
                )
                if f.is_valid():
                    for fname in f.fields:
                        setattr(scom, fname, f.cleaned_data.get(fname))
                    if user_ok:
                        scom.cree_par = user
                    scom.save()

    # Horodatage de validation + statut + cree_par racine
    instance.statut = data.get("statut", "termine") if hasattr(data, "get") else "termine"
    instance.conclusion = data.get("conclusion", "") if hasattr(data, "get") else ""
    if user_ok:
        instance.cree_par = user
    instance.save(update_fields=["statut", "conclusion", "cree_par", "updated_at"]
                  if user_ok else ["statut", "conclusion", "updated_at"])
    return instance


# ============================================================
# Dictionnaires de modèles par bloc
# ============================================================

def observation_models():
    from .models import (
        ObservationAppareilInstance,
        ObservationSigneCocherInstance,
        ObservationSigneCompleterInstance,
        ObservationTempsInstance,
    )
    return {
        "appareil_instance": ObservationAppareilInstance,
        "temps_instance": ObservationTempsInstance,
        "signe_cocher_instance": ObservationSigneCocherInstance,
        "signe_completer_instance": ObservationSigneCompleterInstance,
    }


def evolution_models():
    from .models import (
        EvolutionAppareilInstance,
        EvolutionSigneCocherInstance,
        EvolutionSigneCompleterInstance,
        EvolutionTempsInstance,
    )
    return {
        "appareil_instance": EvolutionAppareilInstance,
        "temps_instance": EvolutionTempsInstance,
        "signe_cocher_instance": EvolutionSigneCocherInstance,
        "signe_completer_instance": EvolutionSigneCompleterInstance,
    }


# ============================================================
# CLONAGE GABARIT → TEMPLATE CONCRET
# ============================================================

def _clone_gabarit_content(gabarit, template, models_classes):
    """Copie la hiérarchie Gabarit → Template concret."""
    for app_g in gabarit.appareils.all().order_by("ordre"):
        app = models_classes["appareil"].objects.create(
            template=template,
            appareil=app_g.appareil,
            ordre=app_g.ordre,
            description=app_g.description,
        )
        for temps_g in app_g.temps.all().order_by("ordre"):
            temps = models_classes["temps"].objects.create(
                appareil_template=app,
                nom=temps_g.nom,
                ordre=temps_g.ordre,
                description=temps_g.description,
            )
            for sc_g in temps_g.signes_cocher.all().order_by("ordre"):
                models_classes["signe_cocher"].objects.create(
                    temps_template=temps,
                    nom=sc_g.nom,
                    ordre=sc_g.ordre,
                    description=sc_g.description,
                )
            for scom_g in temps_g.signes_completer.all().order_by("ordre"):
                models_classes["signe_completer"].objects.create(
                    temps_template=temps,
                    nom=scom_g.nom,
                    type_valeur=scom_g.type_valeur,
                    options=scom_g.options,
                    unite=scom_g.unite,
                    valeur_min=scom_g.valeur_min,
                    valeur_max=scom_g.valeur_max,
                    ordre=scom_g.ordre,
                    description=scom_g.description,
                )


def clone_gabarit_to_observation(gabarit, service, nom=None):
    """Crée un ObservationTemplate à partir d'un gabarit, pour un service."""
    from .models import (
        ObservationAppareilTemplate,
        ObservationSigneCocherTemplate,
        ObservationSigneCompleterTemplate,
        ObservationTemplate,
        ObservationTempsTemplate,
    )
    template = ObservationTemplate.objects.create(
        nom=nom or gabarit.nom,
        description=gabarit.description,
        service=service,
    )
    _clone_gabarit_content(gabarit, template, {
        "appareil": ObservationAppareilTemplate,
        "temps": ObservationTempsTemplate,
        "signe_cocher": ObservationSigneCocherTemplate,
        "signe_completer": ObservationSigneCompleterTemplate,
    })
    return template


def clone_gabarit_to_evolution(gabarit, patient, hospitalisation=None, nom=None):
    """Crée un EvolutionTemplate à partir d'un gabarit, pour un patient."""
    from .models import (
        EvolutionAppareilTemplate,
        EvolutionSigneCocherTemplate,
        EvolutionSigneCompleterTemplate,
        EvolutionTemplate,
        EvolutionTempsTemplate,
    )
    template = EvolutionTemplate.objects.create(
        nom=nom or gabarit.nom,
        description=gabarit.description,
        patient=patient,
        hospitalisation=hospitalisation,
    )
    _clone_gabarit_content(gabarit, template, {
        "appareil": EvolutionAppareilTemplate,
        "temps": EvolutionTempsTemplate,
        "signe_cocher": EvolutionSigneCocherTemplate,
        "signe_completer": EvolutionSigneCompleterTemplate,
    })
    return template






"""
Services M08 — helpers de requêtage réutilisables par les autres apps.

Placé ici (et non dans views_web.py) pour éviter les imports circulaires
entre `patients` et `observations`.
"""

def get_observations_context(patient):
    """
    Contexte M08 pour un patient donné.

    Utilisé par :
    - `patients.views.PatientDetailView` (onglet Observations)
    - `observations.views_web.patient_observations` (page dédiée)

    Retourne un dict {observations, evolutions} prêt à être fusionné
    dans le contexte d'une vue.
    """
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
    return {"observations": observations, "evolutions": evolutions}