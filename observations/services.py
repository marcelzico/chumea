from django.db import transaction

from .models import (
    ObservationAppareilInstance,
    ObservationSigneCocherInstance,
    ObservationSigneCompleterInstance,
    ObservationTempsInstance,
    EvolutionAppareilInstance,
    EvolutionSigneCocherInstance,
    EvolutionSigneCompleterInstance,
    EvolutionTempsInstance,
)


@transaction.atomic
def materialiser_observation(instance):
    """
    Matérialise (ou complète) la structure d'une ObservationInstance
    à partir de son template. Idempotent à tous les niveaux :
    - crée les appareils-instance manquants,
    - crée les temps-instance manquants,
    - crée les signes-instance manquants.
    Ne recrée jamais ce qui existe déjà (clé = template FK).
    """
    template = instance.template

    for app_tpl in template.appareils.all().order_by("ordre"):
        app_inst, _ = ObservationAppareilInstance.objects.get_or_create(
            instance=instance,
            appareil_template=app_tpl,
            defaults={"ordre": app_tpl.ordre},
        )
        for temps_tpl in app_tpl.temps.all().order_by("ordre"):
            temps_inst, _ = ObservationTempsInstance.objects.get_or_create(
                appareil_instance=app_inst,
                temps_template=temps_tpl,
                defaults={"ordre": temps_tpl.ordre},
            )
            for sc_tpl in temps_tpl.signes_cocher.all().order_by("ordre"):
                ObservationSigneCocherInstance.objects.get_or_create(
                    temps_instance=temps_inst,
                    signe_template=sc_tpl,
                )
            for scom_tpl in temps_tpl.signes_completer.all().order_by("ordre"):
                ObservationSigneCompleterInstance.objects.get_or_create(
                    temps_instance=temps_inst,
                    signe_template=scom_tpl,
                    defaults={"unite": scom_tpl.unite or ""},
                )
    return instance




@transaction.atomic
def materialiser_evolution(instance):
    """Idem materialiser_observation, pour une EvolutionInstance."""
    template = instance.template

    for app_tpl in template.appareils.all().order_by("ordre"):
        app_inst, _ = EvolutionAppareilInstance.objects.get_or_create(
            instance=instance,
            appareil_template=app_tpl,
            defaults={"ordre": app_tpl.ordre},
        )
        for temps_tpl in app_tpl.temps.all().order_by("ordre"):
            temps_inst, _ = EvolutionTempsInstance.objects.get_or_create(
                appareil_instance=app_inst,
                temps_template=temps_tpl,
                defaults={"ordre": temps_tpl.ordre},
            )
            for sc_tpl in temps_tpl.signes_cocher.all().order_by("ordre"):
                EvolutionSigneCocherInstance.objects.get_or_create(
                    temps_instance=temps_inst,
                    signe_template=sc_tpl,
                )
            for scom_tpl in temps_tpl.signes_completer.all().order_by("ordre"):
                EvolutionSigneCompleterInstance.objects.get_or_create(
                    temps_instance=temps_inst,
                    signe_template=scom_tpl,
                    defaults={"unite": scom_tpl.unite or ""},
                )
    return instance