from datetime import date
import io
import csv

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from patients.models import Patient
from nutrition.models import Alimentation, CarnetVaccination, Vaccination, ReferentielVaccin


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

    def test_alimentation_liste(self):
        r = self.client.get(reverse('nutrition_web:alimentation_liste'))
        self.assertEqual(r.status_code, 200)

    def test_alimentation_create(self):
        r = self.client.post(reverse('nutrition_web:alimentation_create'), {
            'patient': self.patient.pk,
            'date_evaluation': '2026-01-15',
            'type_alimentation': 'maternel',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Alimentation.objects.count(), 1)

    def test_carnet_create(self):
        r = self.client.post(reverse('nutrition_web:carnet_create'), {
            'patient': self.patient.pk,
            'nom_carnet': 'Carnet Test',
            'statut': 'disponible',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(CarnetVaccination.objects.count(), 1)

    def test_vaccination_create(self):
        ref = ReferentielVaccin.objects.create(code='BCG', libelle='BCG', obligatoire=True)
        r = self.client.post(reverse('nutrition_web:vaccination_create'), {
            'patient': self.patient.pk,
            'type_vaccin': 'pev',
            'vaccin': ref.pk,
            'numero_dose': 1,
            'nombre_dose': 1,
            'date_vaccination': '2026-01-15',
            'gravite': 'aucune',
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Vaccination.objects.count(), 1)

    def test_api_vaccins_manquants(self):
        ReferentielVaccin.objects.create(code='BCG', libelle='BCG', obligatoire=True, age_recommande_mois=0)
        r = self.client.get(reverse('nutrition_web:api_vaccins_manquants', args=[self.patient.pk]))
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data['patient']['numero'], self.patient.numero_patient)
        self.assertIn('BCG', [m['vaccin_code'] for m in data['manquants']])


class ApiViewsTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)
        self.patient = _patient()

    def test_referentiel_list_api(self):
        ReferentielVaccin.objects.create(code='BCG', libelle='BCG')
        r = self.client.get('/api/nutrition/referentiel-vaccins/')
        self.assertEqual(r.status_code, 200)

    def test_vaccinations_manquants_api(self):
        ReferentielVaccin.objects.create(code='BCG', libelle='BCG', obligatoire=True, age_recommande_mois=0)
        url = f'/api/nutrition/vaccinations/manquants/{self.patient.pk}/'
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertIsInstance(r.json(), list)


class ImportExportTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)
        self.patient = _patient()

    def test_import_alimentation_csv_round_trip(self):
        # Export d'abord (vide) — puis import
        ref = ReferentielVaccin.objects.create(code='BCG', libelle='BCG', obligatoire=True)
        csv_content = (
            'patient_numero,date_evaluation,type_alimentation,allaitement_exclusif,'
            'type_allaitement,duree_allaitement,frequence,difficultes_allaitement,'
            'age_sevrage,difficultes_sevrage,age_diversification,aliments_introduits,'
            'tolerance,difficultes_diversification,regime_actuel,frequence_actuelle,'
            'quantite,appetit,difficultes_alimentation,conclusion\n'
            f'{self.patient.numero_patient},2026-01-15,maternel,false,,,,,,,,,,,,,,,\n'
        )
        f = io.BytesIO(csv_content.encode('utf-8-sig'))
        f.name = 'alims.csv'
        r = self.client.post(reverse('nutrition_web:alimentation_import'), {
            'fichier': f, 'mode': 'executer',
        })
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Alimentation.objects.count(), 1)
        a = Alimentation.objects.first()
        self.assertEqual(a.patient_id, self.patient.pk)

    def test_export_alimentation_csv(self):
        Alimentation.objects.create(
            patient=self.patient, type_alimentation='maternel',
            date_evaluation=date(2026, 1, 1),
        )
        r = self.client.post(reverse('nutrition_web:alimentation_export'), {'format': 'csv'})
        self.assertEqual(r.status_code, 200)
        self.assertIn('text/csv', r['Content-Type'])
        content = r.content.decode('utf-8-sig')
        self.assertIn('patient_numero', content)
        self.assertIn(self.patient.numero_patient, content)

    def test_import_vaccination_round_trip(self):
        ReferentielVaccin.objects.create(code='BCG', libelle='BCG', obligatoire=True)
        csv_content = (
            'patient_numero,type_vaccin,vaccin_code,nom_vaccin_autre,doses_pev,'
            'numero_dose,nombre_dose,date_vaccination,lieu_vaccination,observations,gravite\n'
            f'{self.patient.numero_patient},pev,BCG,,"[1]",1,1,2026-01-15,CHU,aucune\n'
        )
        f = io.BytesIO(csv_content.encode('utf-8-sig'))
        f.name = 'vacs.csv'
        r = self.client.post(reverse('nutrition_web:vaccination_import'), {
            'fichier': f, 'mode': 'executer',
        })
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Vaccination.objects.count(), 1)
        
