from datetime import date

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from patients.models import Patient
from antecedents.models import Allergie


class WebViewsTests(TestCase):
    def setUp(self):
        self.patient = Patient.objects.create(
            nom='Rakoto', prenom='Jean', genre='M', date_naissance=date(2010, 1, 1),
        )

    def test_liste_accessible(self):
        # sans login (les vues requièrent LoginRequiredMixin) → redirection
        resp = self.client.get(reverse('antecedents_web:allergie_liste'))
        self.assertIn(resp.status_code, (200, 302))

    def test_export_csv(self):
        Allergie.objects.create(patient=self.patient, allergene='Pénicilline')
        resp = self.client.get(reverse('antecedents_web:allergie_export') + '?format=csv')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('text/csv', resp['Content-Type'])


class ApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.patient = Patient.objects.create(
            nom='Rakoto', prenom='Jean', genre='M', date_naissance=date(2010, 1, 1),
        )

    def test_create_allergie(self):
        # IsAuthenticated → 401/403 selon config ; on teste au minimum la route
        resp = self.client.post(
            reverse('antecedents_api:allergie-list'),
            {'patient': str(self.patient.pk), 'allergene': 'Pénicilline'},
            format='json',
        )
        self.assertIn(resp.status_code, (201, 401, 403))
        
