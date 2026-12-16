from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase

from patients.models import Patient
from nutrition.models import (
    Allaitement, Alimentation, VaccinationPev, VaccinationHorsPev,
)


def _patient(numero='PAT-TEST-000001'):
    return Patient.objects.create(
        numero_patient=numero, nom='Test', prenom='Patient',
        genre='M', date_naissance=date(2020, 1, 1),
    )


class AllaitementTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_creation_et_str(self):
        a = Allaitement.objects.create(
            patient=self.patient, type_allaitement='maternel_exclusif',
        )
        self.assertIn(self.patient.numero_patient, str(a))

    def test_one_to_one(self):
        Allaitement.objects.create(patient=self.patient, type_allaitement='maternel_exclusif')
        with self.assertRaises(Exception):
            Allaitement.objects.create(patient=self.patient, type_allaitement='mixte')

    def test_soft_delete(self):
        a = Allaitement.objects.create(patient=self.patient, type_allaitement='maternel_exclusif')
        a.delete()
        self.assertFalse(Allaitement.objects.filter(pk=a.pk).exists())
        self.assertTrue(Allaitement.all_objects.filter(pk=a.pk).exists())


class AlimentationTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_creation_et_str(self):
        a = Alimentation.objects.create(
            patient=self.patient, type_alimentation='Diversifiée',
        )
        self.assertIn(self.patient.numero_patient, str(a))

    def test_plusieurs_par_patient(self):
        Alimentation.objects.create(patient=self.patient, type_alimentation='A')
        Alimentation.objects.create(patient=self.patient, type_alimentation='B')
        self.assertEqual(self.patient.alimentations.count(), 2)


class VaccinationPevTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_creation_et_str(self):
        v = VaccinationPev.objects.create(
            patient=self.patient, carnet_ref='CARNET-1',
            bcg=True, date_bcg=date(2026, 1, 15),
        )
        self.assertIn(self.patient.numero_patient, str(v))

    def test_one_to_one(self):
        VaccinationPev.objects.create(patient=self.patient)
        with self.assertRaises(Exception):
            VaccinationPev.objects.create(patient=self.patient)

    def test_conclusion_choices(self):
        v = VaccinationPev.objects.create(
            patient=self.patient, conclusion='complete',
        )
        self.assertEqual(v.conclusion, 'complete')


class VaccinationHorsPevTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_creation_et_str(self):
        v = VaccinationHorsPev.objects.create(
            patient=self.patient, vaccin='Vaccin X', dose_recu=1,
            dose_total_prevu=2, date=date(2026, 3, 1),
        )
        self.assertIn(self.patient.numero_patient, str(v))
        self.assertIn('Vaccin X', str(v))

    def test_clean_dose_recu_zero(self):
        v = VaccinationHorsPev(patient=self.patient, vaccin='X', dose_recu=0, dose_total_prevu=1)
        with self.assertRaises(ValidationError):
            v.full_clean()

    def test_clean_dose_superieure(self):
        v = VaccinationHorsPev(patient=self.patient, vaccin='X', dose_recu=3, dose_total_prevu=2)
        with self.assertRaises(ValidationError):
            v.full_clean()

    def test_plusieurs_par_patient(self):
        VaccinationHorsPev.objects.create(patient=self.patient, vaccin='X')
        VaccinationHorsPev.objects.create(patient=self.patient, vaccin='Y')
        self.assertEqual(self.patient.vaccinations_hors_pev.count(), 2)

