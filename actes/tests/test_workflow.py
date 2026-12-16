"""Tests des workflows M11 — actes (valider)."""
from django.test import TestCase
from django.utils import timezone

from patients.models import Patient

from actes.models import ExamenPrescription


class ExamenWorkflowTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001',
            nom='Rakoto', prenom='Jean', genre='M', date_naissance='2020-03-15',
        )

    def test_valider(self):
        e = ExamenPrescription.objects.create(
            patient=self.patient, type_examen='biologie',
            nom_examen='Goutte épaisse', statut='realise',
        )
        self.assertIsNone(e.date_validation)

        e.valider()

        e.refresh_from_db()
        self.assertEqual(e.statut, 'valide')
        self.assertIsNotNone(e.date_validation)

    def test_valider_idempotent(self):
        e = ExamenPrescription.objects.create(
            patient=self.patient, type_examen='biologie',
            nom_examen='GE', statut='realise',
        )
        e.valider()
        date1 = e.date_validation
        e.valider()
        e.refresh_from_db()
        self.assertEqual(e.date_validation, date1)