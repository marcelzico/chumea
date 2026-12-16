from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from patients.models import Patient
from .models import Visite, SuiviPostHospitalisation

Utilisateur = get_user_model()


class VisiteViewTests(TestCase):
    def setUp(self):
        self.user = Utilisateur.objects.create_user(
            username='tester', password='secret',
        )
        self.client.force_login(self.user)
        self.patient = Patient.objects.create(
            nom='Rakoto', prenom='Jean', genre='M',
            date_naissance=date(1990, 1, 1),
        )

    def test_liste(self):
        r = self.client.get(reverse('consultations_web:visite_liste'))
        self.assertEqual(r.status_code, 200)

    def test_creation(self):
        r = self.client.post(reverse('consultations_web:visite_create'), {
            'patient': str(self.patient.pk),
            'type_visite': 'consultation_externe',
            'date': '2026-06-15',
            'statut': 'en_cours',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Visite.objects.count(), 1)


class SuiviViewTests(TestCase):
    def setUp(self):
        self.user = Utilisateur.objects.create_user(
            username='tester', password='secret',
        )
        self.client.force_login(self.user)
        self.patient = Patient.objects.create(
            nom='Rakoto', prenom='Jean', genre='M',
            date_naissance=date(1990, 1, 1),
        )

    def test_liste(self):
        r = self.client.get(reverse('consultations_web:suivi_liste'))
        self.assertEqual(r.status_code, 200)


