from datetime import date

from django.test import TestCase

from patients.models import Patient
from obstetrique.models import Grossesse, Accouchement


def _patient(numero='PAT-TEST-000001', nom='Rakoto', prenom='Jean'):
    return Patient.objects.create(
        numero_patient=numero, nom=nom, prenom=prenom,
        genre='F', date_naissance=date(1995, 5, 10),
    )


class GrossesseModelTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_creation_et_str(self):
        g = Grossesse.objects.create(patient=self.patient, gravida=2, parite=1)
        self.assertEqual(Grossesse.objects.count(), 1)
        self.assertIn(self.patient.numero_patient, str(g))

    def test_soft_delete(self):
        g = Grossesse.objects.create(patient=self.patient)
        g.delete()
        self.assertEqual(Grossesse.objects.count(), 0)
        self.assertEqual(Grossesse.all_objects.count(), 1)

    def test_serologie_json(self):
        g = Grossesse.objects.create(
            patient=self.patient,
            serologie_faite={'vih': True, 'vdrl': True},
            serologie_resultat={'vih': 'negatif', 'vdrl': 'negatif'},
        )
        g.refresh_from_db()
        self.assertTrue(g.serologie_faite['vih'])
        self.assertEqual(g.serologie_resultat['vdrl'], 'negatif')

    def test_prise_faf(self):
        g = Grossesse.objects.create(patient=self.patient, prise_faf=True, duree_faf_mois=3)
        self.assertTrue(g.prise_faf)
        self.assertEqual(g.duree_faf_mois, 3)


class AccouchementModelTest(TestCase):
    def setUp(self):
        self.patient = _patient(numero='PAT-TEST-000002')

    def test_creation_et_str(self):
        a = Accouchement.objects.create(
            patient=self.patient, voie='basse', terme='a_terme', poids_naissance=3200,
        )
        self.assertEqual(Accouchement.objects.count(), 1)
        self.assertIn(self.patient.numero_patient, str(a))
    
    