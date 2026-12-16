"""Tests des modèles M11 — diagnostics."""
import uuid

from django.test import TestCase
from django.utils import timezone

from patients.models import Patient

from diagnostics.models import Diagnostic


class DiagnosticTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001',
            nom='Rakoto', prenom='Jean', genre='M', date_naissance='2020-03-15',
        )

    def test_creation(self):
        d = Diagnostic.objects.create(
            patient=self.patient,
            type='principal',
            libelle='Paludisme',
            code_cim='B54',
        )
        self.assertIsInstance(d.id, uuid.UUID)
        self.assertEqual(d.get_type_display(), 'Principal')
        self.assertEqual(d.get_statut_display(), 'Présomption')

    def test_str(self):
        d = Diagnostic.objects.create(
            patient=self.patient, libelle='Paludisme', type='principal',
        )
        self.assertIn('Paludisme', str(d))
        self.assertIn('Principal', str(d))
        self.assertIn('PAT-2026-000001', str(d))

    def test_problem_libelle(self):
        d = Diagnostic.objects.create(
            patient=self.patient, libelle='Paludisme',
            problem_libelle='Fièvre prolongée',
        )
        self.assertEqual(d.problem_libelle, 'Fièvre prolongée')

    def test_code_cim_blank(self):
        d = Diagnostic.objects.create(patient=self.patient, libelle='Autre')
        self.assertEqual(d.code_cim, '')