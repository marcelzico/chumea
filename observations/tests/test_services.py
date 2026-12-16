"""
Tests services M08 : matérialisation, sauvegarde, clonage gabarit.
"""
import pytest

from observations.models import (
    EvolutionAppareilTemplate,
    EvolutionSigneCocherTemplate,
    EvolutionSigneCompleterTemplate,
    EvolutionTempsTemplate,
    GabaritAppareil,
    GabaritSigneCompleter,
    GabaritTemplate,
    GabaritTemps,
    ObservationAppareilInstance,
    ObservationSigneCocherInstance,
    ObservationSigneCompleterInstance,
    ObservationTempsInstance,
)
from observations.services import (
    clone_gabarit_to_evolution,
    clone_gabarit_to_observation,
    evolution_models,
    materialiser_instance,
    observation_models,
    sauvegarder_instance,
)


@pytest.mark.django_db
def test_materialiser_instance_observation(observation_template, patient, monkeypatch):
    # On ne dépend pas de M10 : on crée une instance sans admission via .objects
    from observations.models import ObservationInstance
    # Simulation : admission factice en monkeypatch de la OneToOne.
    # Alternative : créer via ObservationInstance.objects.create avec
    # admission_id bidon → impossible sans M10. On teste la matérialisation
    # en construisant une ObservationInstance "libre" via un stub.
    instance = ObservationInstance(
        template=observation_template, patient=patient,
    )
    # On crée sans admission pour tester uniquement la matérialisation.
    # (En prod, l'admission est obligatoire.)
    ObservationInstance.objects.create(
        template=observation_template, patient=patient,
        admission_id="00000000-0000-0000-0000-000000000000",  # bidon, test only
    )
    instance = ObservationInstance.all_objects.last()
    materialiser_instance(instance, observation_template, observation_models())

    assert instance.appareils.count() == 1
    app = instance.appareils.first()
    assert app.temps.count() == 1
    temps = app.temps.first()
    assert temps.signes_cocher.count() == 1
    assert temps.signes_completer.count() == 1


@pytest.mark.django_db
def test_sauvegarder_instance_avec_user(observation_template, patient, django_user_model):
    user = django_user_model.objects.create_user(username="u2", password="x")
    from observations.models import ObservationInstance
    ObservationInstance.objects.create(
        template=observation_template, patient=patient,
        admission_id="00000000-0000-0000-0000-000000000001",
    )
    instance = ObservationInstance.all_objects.last()
    materialiser_instance(instance, observation_template, observation_models())

    temps = instance.appareils.first().temps.first()
    sc = temps.signes_cocher.first()
    scom = temps.signes_completer.first()

    data = {
        f"temps_{temps.id}-observations": "RAS",
        f"cocher_{sc.id}-present": "present",
        f"completer_{scom.id}-valeur_nombre": "38.5",
        "conclusion": "OK",
        "statut": "valide",
    }
    sauvegarder_instance(instance, data, user=user)

    sc.refresh_from_db()
    scom.refresh_from_db()
    instance.refresh_from_db()
    assert sc.cree_par_id == user.pk
    assert scom.cree_par_id == user.pk
    assert instance.cree_par_id == user.pk
    assert instance.statut == "valide"


@pytest.mark.django_db
def test_clone_gabarit_to_observation(gabarit_simple, service):
    tpl = clone_gabarit_to_observation(gabarit_simple, service, nom="Clone")
    assert tpl.nom == "Clone"
    assert tpl.service == service
    assert tpl.appareils.count() == 1
    app = tpl.appareils.first()
    assert app.appareil == "digestif"
    temps = app.temps.first()
    assert temps.signes_cocher.count() == 1
    assert temps.signes_completer.count() == 1


@pytest.mark.django_db
def test_clone_gabarit_to_evolution(gabarit_simple, patient):
    tpl = clone_gabarit_to_evolution(gabarit_simple, patient, nom="CloneEvo")
    assert tpl.patient == patient
    assert tpl.appareils.count() == 1


