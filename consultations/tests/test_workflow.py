from datetime import date, time

from django.test import TestCase

from patients.models import Patient
from .models import Visite, SuiviPostHospitalisation


class WorkflowVisiteTests(TestCase):
    def test_en_cours_vers_terminee(self):
        p = Patient.objects.create(nom='R', prenom='J', genre='M', date_naissance=date(1990, 1, 1))
        v = Visite.objects.create(
            patient=p, type_visite='urgence', date=date(2026, 6, 15), heure_debut=time(10, 0),
        )
        self.assertEqual(v.statut, 'en_cours')
        v.clore(conclusion='Traité', decision='retour_domicile')
        v.refresh_from_db()
        self.assertEqual(v.statut, 'terminee')
        self.assertIsNotNone(v.heure_fin)


class WorkflowSuiviTests(TestCase):
    def test_planifie_vers_realise(self):
        p = Patient.objects.create(nom='R', prenom='J', genre='M', date_naissance=date(1990, 1, 1))
        s = SuiviPostHospitalisation.objects.create(patient=p, type_suivi='consultation')
        self.assertEqual(s.statut, 'planifie')
        s.realiser()
        s.refresh_from_db()
        self.assertEqual(s.statut, 'realise')

