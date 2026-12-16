from datetime import date

from django.db import IntegrityError
from django.test import TestCase

from patients.models import Patient
from social.models import Social


def _patient(numero, nom='Rabe', prenom='Soa'):
    return Patient.objects.create(
        numero_patient=numero, nom=nom, prenom=prenom,
        genre='F', date_naissance=date(1990, 1, 1),
    )


class SocialModelTest(TestCase):
    def setUp(self):
        self.patient = _patient('PAT-TEST-100001')

    def test_creation_et_str(self):
        s = Social.objects.create(patient=self.patient, nom_mere='Rasoanaivo', cuisine_dehors=True)
        self.assertEqual(Social.objects.count(), 1)
        self.assertIn(self.patient.numero_patient, str(s))
        self.assertTrue(s.cuisine_dehors)

    def test_one_to_one_unicite(self):
        Social.objects.create(patient=self.patient)
        with self.assertRaises(IntegrityError):
            Social.objects.create(patient=self.patient)

    def test_soft_delete(self):
        s = Social.objects.create(patient=self.patient)
        s.delete()
        self.assertEqual(Social.objects.count(), 0)
        self.assertEqual(Social.all_objects.count(), 1)

