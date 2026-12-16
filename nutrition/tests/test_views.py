from datetime import date
import io

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from patients.models import Patient
from nutrition.models import Allaitement, Alimentation, VaccinationPev, VaccinationHorsPev


Utilisateur = get_user_model()


def _user():
    return Utilisateur.objects.create_user(
        email='test@chumea.mg', password='test1234',
        nom='Test', prenom='User',
    )


def _patient(numero='PAT-TEST-000001'):
    return Patient.objects.create(
        numero_patient=numero, nom='Test', prenom='Patient',
        genre='M', date_naissance=date(2020, 1, 1),
    )


class WebViewsTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)
        self.patient = _patient()

    def test_accueil(self):
        r = self.client.get(reverse('nutrition_web:accueil'))
        self.assertEqual(r.status_code, 200)

    def test_allaitement_create(self):
        r = self.client.post(reverse('nutrition_web:allaitement_create'), {
            'patient': self.patient.pk,
            'type_allaitement': 'maternel_exclusif',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Allaitement.objects.count(), 1)

    def test_alimentation_create(self):
        r = self.client.post(reverse('nutrition_web:alimentation_create'), {
            'patient': self.patient.pk,
            'type_alimentation': 'Diversifiée',
            'conclusion': 'normocalorique',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Alimentation.objects.count(), 1)

    def test_vaccination_pev_create(self):
        r = self.client.post(reverse('nutrition_web:vaccination_pev_create'), {
            'patient': self.patient.pk,
            'carnet_ref': 'CARNET-1',
            'multiple_lieu': False,
            'bcg': True,
            'date_bcg': '2026-01-15',
            'conclusion': 'complete',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(VaccinationPev.objects.count(), 1)

    def test_vaccination_hors_pev_create(self):
        r = self.client.post(reverse('nutrition_web:vaccination_hors_pev_create'), {
            'patient': self.patient.pk,
            'vaccin': 'Vaccin X',
            'dose_recu': 1,
            'dose_total_prevu': 2,
            'date': '2026-03-01',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(VaccinationHorsPev.objects.count(), 1)


class ApiViewsTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)
        self.patient = _patient()

    def test_allaitement_list_api(self):
        r = self.client.get('/api/nutrition/allaitements/')
        self.assertEqual(r.status_code, 200)

    def test_alimentation_list_api(self):
        r = self.client.get('/api/nutrition/alimentations/')
        self.assertEqual(r.status_code, 200)

    def test_vaccination_pev_list_api(self):
        r = self.client.get('/api/nutrition/vaccinations-pev/')
        self.assertEqual(r.status_code, 200)

    def test_vaccination_hors_pev_list_api(self):
        r = self.client.get('/api/nutrition/vaccinations-hors-pev/')
        self.assertEqual(r.status_code, 200)


class ImportExportTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)
        self.patient = _patient()

    def test_import_allaitement_csv(self):
        csv_content = (
            'patient_numero,type_allaitement,age_allaitement_maternel_exclusif,'
            'frequence_allaitement,age_diversification,aliment_diversification,'
            'age_sevrage,remarque\n'
            f'{self.patient.numero_patient},maternel_exclusif,6,5_6,6,Bouillie,24,\n'
        )
        f = io.BytesIO(csv_content.encode('utf-8-sig'))
        f.name = 'allait.csv'
        r = self.client.post(reverse('nutrition_web:allaitement_import'), {
            'fichier': f, 'mode': 'executer',
        })
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Allaitement.objects.count(), 1)

    def test_export_alimentation_csv(self):
        Alimentation.objects.create(patient=self.patient, type_alimentation='Diversifiée')
        r = self.client.post(reverse('nutrition_web:alimentation_export'), {'format': 'csv'})
        self.assertEqual(r.status_code, 200)
        self.assertIn('text/csv', r['Content-Type'])
        content = r.content.decode('utf-8-sig')
        self.assertIn('patient_numero', content)
        self.assertIn(self.patient.numero_patient, content)

