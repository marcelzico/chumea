"""
Tests modèles M08 : création template, __str__, Meta, soft delete.
"""
import pytest

from observations.models import (
    GabaritTemplate,
    ObservationInstance,
    ObservationTemplate,
)


@pytest.mark.django_db
def test_observation_template_creation(service):
    tpl = ObservationTemplate.objects.create(
        nom="Test", service=service, description="desc",
    )
    assert tpl.pk is not None
    assert str(tpl) == "Test v1"
    assert tpl.est_actif is True


@pytest.mark.django_db
def test_observation_template_ordering(service):
    ObservationTemplate.objects.create(nom="B", service=service, version=1)
    ObservationTemplate.objects.create(nom="A", service=service, version=2)
    noms = list(ObservationTemplate.objects.values_list("nom", flat=True))
    assert noms == ["A", "B"]


@pytest.mark.django_db
def test_observation_instance_cree_par_is_fk(observation_template, patient, django_user_model):
    user = django_user_model.objects.create_user(
        username="u1", password="x",
    )
    # On ne peut pas créer d'ObservationInstance sans Admission (M10),
    # on vérifie juste que le champ est une FK.
    field = ObservationInstance._meta.get_field("cree_par")
    assert field.is_relation
    assert field.remote_field.model is not None


@pytest.mark.django_db
def test_gabarit_soft_delete(gabarit_simple):
    pk = gabarit_simple.pk
    gabarit_simple.delete()
    assert GabaritTemplate.objects.filter(pk=pk).count() == 0
    assert GabaritTemplate.all_objects.filter(pk=pk).count() == 1


@pytest.mark.django_db
def test_gabarit_str(gabarit_simple):
    assert str(gabarit_simple) == "[Général] Gabarit test"