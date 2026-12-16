"""Tests des vues web M11 — diagnostics."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from patients.models import Patient

from diagnostics.models import Diagnostic

User = get_user_model()


class DiagnosticViewsTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username='u', password='p')
        cls.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001',
            nom='Rakoto', prenom='Jean', genre='M', date_naissance='2020-03-15',
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_liste_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('diagnostics_web:diagnostic_liste'))
        self.assertEqual(response.status_code, 302)

    def test_create(self):
        response = self.client.post(reverse('diagnostics_web:diagnostic_create'), {
            'patient': self.patient.pk,
            'type': 'principal',
            'libelle': 'Paludisme',
            'code_cim': 'B54',
            'statut': 'presomption',
        })
        self.assertEqual(response.status_code, 302)
        d = Diagnostic.objects.first()
        self.assertIsNotNone(d)
        self.assertEqual(d.id_auteur, self.user)
        self.assertEqual(d.libelle, 'Paludisme')

    def test_detail(self):
        d = Diagnostic.objects.create(patient=self.patient, libelle='Paludisme')
        response = self.client.get(reverse('diagnostics_web:diagnostic_detail', args=[d.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Paludisme')

    def test_delete_soft(self):
        d = Diagnostic.objects.create(patient=self.patient, libelle='X')
        response = self.client.post(
            reverse('diagnostics_web:diagnostic_delete', args=[d.pk]),
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Diagnostic.objects.count(), 0)
        self.assertEqual(Diagnostic.all_objects.count(), 1)

    def test_import_csv(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        contenu = (
            "patient_numero,problem_libelle,type,libelle,code_cim,date_diagnostic,statut\n"
            f"{self.patient.numero_patient},,principal,Paludisme,B54,2026-03-15 10:30,confirme\n"
        ).encode('utf-8')
        fichier = SimpleUploadedFile('diag.csv', contenu, content_type='text/csv')
        response = self.client.post(reverse('diagnostics_web:diagnostic_import'), {
            'fichier': fichier, 'mode': 'executer',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Diagnostic.objects.count(), 1)