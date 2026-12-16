from datetime import date, time

from django.test import TestCase
from django.utils import timezone

from patients.models import Patient
from .models import Visite, SuiviPostHospitalisation


def _patient():
    return Patient.objects.create(
        nom='Rakoto', prenom='Jean', genre='M',
        date_naissance=date(1990, 1, 1),
    )


class VisiteModelTests(TestCase):
    def test_creation_et_str(self):
        p = _patient()
        v = Visite.objects.create(
            patient=p, type_visite='consultation_externe', date=date(2026, 6, 15),
        )
        self.assertEqual(v.statut, 'en_cours')
        self.assertIn(p.numero_patient, str(v))

    def test_clore(self):
        p = _patient()
        v = Visite.objects.create(
            patient=p, type_visite='consultation_externe', date=date(2026, 6, 15),
            heure_debut=time(8, 30),
        )
        v.clore(conclusion='OK', decision='retour_domicile')
        v.refresh_from_db()
        self.assertEqual(v.statut, 'terminee')
        self.assertEqual(v.conclusion, 'OK')
        self.assertEqual(v.decision, 'retour_domicile')
        self.assertIsNotNone(v.heure_fin)


class SuiviModelTests(TestCase):
    def test_creation_et_str(self):
        p = _patient()
        s = SuiviPostHospitalisation.objects.create(
            patient=p, type_suivi='consultation', date_heure=timezone.now(),
        )
        self.assertEqual(s.statut, 'planifie')
        self.assertIn(p.numero_patient, str(s))

    def test_workflow_realiser_annuler(self):
        p = _patient()
        s = SuiviPostHospitalisation.objects.create(patient=p, type_suivi='consultation')
        s.realiser()
        s.refresh_from_db()
        self.assertEqual(s.statut, 'realise')
        s2 = SuiviPostHospitalisation.objects.create(patient=p, type_suivi='telephone')
        s2.annuler()
        s2.refresh_from_db()
        self.assertEqual(s2.statut, 'annule')

