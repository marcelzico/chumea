from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from patients.models import Patient
from nutrition.models import (
    Alimentation, CarnetVaccination, Vaccination, ReferentielVaccin,
    vaccins_manquants_pour_patient,
)


def _patient(numero='PAT-TEST-000001', **kwargs):
    defaults = {
        'numero_patient': numero,
        'nom': 'Test',
        'prenom': 'Patient',
        'genre': 'M',
        'date_naissance': date(2020, 1, 1),
    }
    defaults.update(kwargs)
    return Patient.objects.create(**defaults)


class ReferentielVaccinTest(TestCase):
    def test_creation_et_str(self):
        r = ReferentielVaccin.objects.create(
            code='TEST1', libelle='Vaccin Test', age_recommande_mois=2,
            obligatoire=True, doses_pev=[{'numero': 1, 'age_mois': 2}],
        )
        self.assertIn('TEST1', str(r))
        self.assertIn('Vaccin Test', str(r))

    def test_code_unique(self):
        ReferentielVaccin.objects.create(code='UNIQ', libelle='A')
        with self.assertRaises(Exception):
            ReferentielVaccin.objects.create(code='UNIQ', libelle='B')

    def test_ordering_par_age(self):
        ReferentielVaccin.objects.create(code='B', libelle='B', age_recommande_mois=9)
        ReferentielVaccin.objects.create(code='A', libelle='A', age_recommande_mois=2)
        codes = list(ReferentielVaccin.objects.values_list('code', flat=True))
        self.assertEqual(codes, ['A', 'B'])


class AlimentationTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_creation_et_str(self):
        a = Alimentation.objects.create(
            patient=self.patient, type_alimentation='maternel',
            date_evaluation=date(2026, 1, 1),
        )
        self.assertIn(self.patient.numero_patient, str(a))
        self.assertIn('Allaitement', str(a))

    def test_soft_delete(self):
        a = Alimentation.objects.create(
            patient=self.patient, type_alimentation='maternel',
            date_evaluation=date(2026, 1, 1),
        )
        a.delete()
        self.assertFalse(Alimentation.objects.filter(pk=a.pk).exists())
        self.assertTrue(Alimentation.all_objects.filter(pk=a.pk).exists())
        a.restore()
        self.assertTrue(Alimentation.objects.filter(pk=a.pk).exists())

    def test_ordering_date_desc(self):
        Alimentation.objects.create(patient=self.patient, type_alimentation='maternel', date_evaluation=date(2026, 1, 1))
        Alimentation.objects.create(patient=self.patient, type_alimentation='artificiel', date_evaluation=date(2026, 2, 1))
        dates = list(Alimentation.objects.values_list('date_evaluation', flat=True))
        self.assertEqual(dates[0], date(2026, 2, 1))


class CarnetVaccinationTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_plusieurs_carnets_autorises(self):
        CarnetVaccination.objects.create(patient=self.patient, nom_carnet='Carnet A')
        CarnetVaccination.objects.create(patient=self.patient, nom_carnet='Carnet B')
        self.assertEqual(self.patient.carnets_vaccination.count(), 2)

    def test_unicite_patient_nom(self):
        CarnetVaccination.objects.create(patient=self.patient, nom_carnet='Unique')
        with self.assertRaises(Exception):
            CarnetVaccination.objects.create(patient=self.patient, nom_carnet='Unique')

    def test_str(self):
        c = CarnetVaccination.objects.create(patient=self.patient, nom_carnet='Mon Carnet')
        self.assertIn('Mon Carnet', str(c))
        self.assertIn(self.patient.numero_patient, str(c))


class VaccinationTest(TestCase):
    def setUp(self):
        self.patient = _patient()
        self.vaccin = ReferentielVaccin.objects.create(
            code='BCGX', libelle='BCG Test', age_recommande_mois=0, obligatoire=True,
        )

    def test_creation_et_str(self):
        v = Vaccination.objects.create(
            patient=self.patient, vaccin=self.vaccin, numero_dose=1,
            date_vaccination=date(2026, 1, 1),
        )
        self.assertIn(self.vaccin.code, str(v))
        self.assertIn('dose 1', str(v))

    def test_unicite_patient_vaccin_dose(self):
        Vaccination.objects.create(
            patient=self.patient, vaccin=self.vaccin, numero_dose=1,
            date_vaccination=date(2026, 1, 1),
        )
        with self.assertRaises(Exception):
            Vaccination.objects.create(
                patient=self.patient, vaccin=self.vaccin, numero_dose=1,
                date_vaccination=date(2026, 2, 1),
            )

    def test_doses_pev_json(self):
        v = Vaccination.objects.create(
            patient=self.patient, vaccin=self.vaccin, numero_dose=1,
            doses_pev=[1], date_vaccination=date(2026, 1, 1),
        )
        v.refresh_from_db()
        self.assertEqual(v.doses_pev, [1])

    def test_clean_sans_vaccin_ni_nom(self):
        v = Vaccination(patient=self.patient, numero_dose=1, date_vaccination=date(2026, 1, 1))
        with self.assertRaises(ValidationError):
            v.full_clean()

    def test_clean_numero_dose_superieur_nombre(self):
        v = Vaccination(
            patient=self.patient, vaccin=self.vaccin,
            numero_dose=3, nombre_dose=2, date_vaccination=date(2026, 1, 1),
        )
        with self.assertRaises(ValidationError):
            v.full_clean()


class VaccinsManquantsTest(TestCase):
    def setUp(self):
        self.patient = _patient()
        ReferentielVaccin.objects.create(code='BCG', libelle='BCG', age_recommande_mois=0, obligatoire=True)
        ReferentielVaccin.objects.create(code='PENTA1', libelle='Penta1', age_recommande_mois=2, obligatoire=True)

    def test_tous_manquants_au_depart(self):
        manquants = vaccins_manquants_pour_patient(self.patient)
        codes = [m['vaccin'].code for m in manquants]
        self.assertIn('BCG', codes)
        self.assertIn('PENTA1', codes)

    def test_apres_vaccination(self):
        vaccin_bcg = ReferentielVaccin.objects.get(code='BCG')
        Vaccination.objects.create(
            patient=self.patient, vaccin=vaccin_bcg, numero_dose=1,
            doses_pev=[1], date_vaccination=date(2026, 1, 1),
        )
        manquants = vaccins_manquants_pour_patient(self.patient)
        codes = [m['vaccin'].code for m in manquants]
        self.assertNotIn('BCG', codes)
        self.assertIn('PENTA1', codes)
        

