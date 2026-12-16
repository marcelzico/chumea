"""
Tests vues M08 : endpoints API + statuts HTTP + contextes web.
"""
import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_observation_detail_json(client, observation_template, patient):
    """Vérifie la sérialisation JSON (sans M10)."""
    # On passe par une ObservationInstance "libre" (admission bidon).
    from observations.models import ObservationInstance
    ObservationInstance.objects.create(
        template=observation_template, patient=patient,
        admission_id="00000000-0000-0000-0000-000000000002",
    )
    instance = ObservationInstance.all_objects.last()
    url = reverse("observations:observation_detail", args=[instance.pk])
    response = client.get(url, HTTP_ACCEPT="application/json")
    assert response.status_code == 200
    payload = response.json()
    assert payload["type"] == "observation"
    assert payload["patient"] == str(patient.pk)


@pytest.mark.django_db
def test_patient_observations_web(client, patient):
    url = reverse("observations_web:patient_observations", args=[patient.pk])
    response = client.get(url)
    assert response.status_code == 200
    assert "observations" in response.context
    assert "evolutions" in response.context
    assert "url_retour" in response.context
    assert "breadcrumb" in response.context


