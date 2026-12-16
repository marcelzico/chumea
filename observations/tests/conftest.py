"""
Fixtures partagées pour les tests M08.
"""
import pytest

from patients.models import Patient
from referentiels.models import Hopital, Service

from observations.models import (
    EvolutionSigneCocherTemplate,
    EvolutionSigneCompleterTemplate,
    EvolutionTemplate,
    EvolutionTempsTemplate,
    EvolutionAppareilTemplate,
    GabaritAppareil,
    GabaritSigneCocher,
    GabaritSigneCompleter,
    GabaritTemplate,
    GabaritTemps,
    ObservationAppareilTemplate,
    ObservationSigneCocherTemplate,
    ObservationSigneCompleterTemplate,
    ObservationTemplate,
    ObservationTempsTemplate,
)


@pytest.fixture
def hopital(db):
    return Hopital.objects.create(code="H01", nom="CHU Mère-Enfant")


@pytest.fixture
def service(db, hopital):
    return Service.objects.create(code="PED", nom="Pédiatrie", hopital=hopital)


@pytest.fixture
def patient(db):
    return Patient.objects.create(
        nom="Rakoto", prenom="Jean", sexe="M",
    )


@pytest.fixture
def gabarit_simple(db):
    """Gabarit avec 1 appareil / 1 temps / 1 signe cocher + 1 signe compléter."""
    gabarit = GabaritTemplate.objects.create(nom="Gabarit test", categorie="general")
    app = GabaritAppareil.objects.create(gabarit=gabarit, appareil="digestif", ordre=1)
    temps = GabaritTemps.objects.create(appareil=app, nom="inspection", ordre=1)
    GabaritSigneCocher.objects.create(temps=temps, nom="Douleur", ordre=1)
    GabaritSigneCompleter.objects.create(
        temps=temps, nom="Température", type_valeur="nombre",
        unite="°C", valeur_min=35.0, valeur_max=42.0, ordre=2,
    )
    return gabarit


@pytest.fixture
def observation_template(db, service):
    """Template d'observation complet."""
    tpl = ObservationTemplate.objects.create(nom="Observation pédiatrie", service=service)
    app = ObservationAppareilTemplate.objects.create(template=tpl, appareil="digestif", ordre=1)
    temps = ObservationTempsTemplate.objects.create(appareil_template=app, nom="inspection", ordre=1)
    ObservationSigneCocherTemplate.objects.create(temps_template=temps, nom="Douleur", ordre=1)
    ObservationSigneCompleterTemplate.objects.create(
        temps_template=temps, nom="Température", type_valeur="nombre", unite="°C", ordre=2,
    )
    return tpl


@pytest.fixture
def evolution_template(db, patient):
    """Template d'évolution complet."""
    tpl = EvolutionTemplate.objects.create(nom="Évolution test", patient=patient)
    app = EvolutionAppareilTemplate.objects.create(template=tpl, appareil="respiratoire", ordre=1)
    temps = EvolutionTempsTemplate.objects.create(appareil_template=app, nom="auscultation", ordre=1)
    EvolutionSigneCocherTemplate.objects.create(temps_template=temps, nom="Toux", ordre=1)
    EvolutionSigneCompleterTemplate.objects.create(
        temps_template=temps, nom="FR", type_valeur="nombre", unite="/min", ordre=2,
    )
    return tpl