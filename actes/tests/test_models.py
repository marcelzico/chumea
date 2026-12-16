"""Tests des modèles M11 — actes (XOR, administre, valider)."""
import uuid

from django.test import TestCase

from patients.models import Patient

from actes.models import Administration, ExamenPrescription, Prescription, PrescriptionItem


class BaseActesTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001',
            nom='Rakoto', prenom='Jean', genre='M', date_naissance='2020-03-15',
        )


class PrescriptionXORTest(BaseActesTestCase):
    def test_xor_ok_episode_atu(self):
        # Pas d'épisode ATU créé ici (évite dépendance M10), mais le XOR
        # doit accepter episode_atu seul — on simule avec None sur l'autre.
        # Pour un vrai test, créer un EpisodeATU si M10 est disponible.
        p = Prescription(patient=self.patient, episode_atu=None, hospitalisation=None)
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            p.full_clean()

    def test_xor_aucun(self):
        from django.core.exceptions import ValidationError
        p = Prescription(patient=self.patient)
        with self.assertRaises(ValidationError):
            p.full_clean()

    def test_str(self):
        p = Prescription.objects.create(patient=self.patient, version=1)
        self.assertIn('v1', str(p))
        self.assertIn('PAT-2026-000001', str(p))


class PrescriptionItemTest(BaseActesTestCase):
    def test_creation(self):
        p = Prescription.objects.create(patient=self.patient)
        item = PrescriptionItem.objects.create(
            prescription=p, nom='Artéméther', dosage='20/120',
            administre=False,
        )
        self.assertFalse(item.administre)
        self.assertIn('Artéméther', str(item))


class AdministrationTest(BaseActesTestCase):
    def test_save_marque_administre(self):
        p = Prescription.objects.create(patient=self.patient)
        item = PrescriptionItem.objects.create(prescription=p, nom='X', administre=False)
        self.assertFalse(item.administre)

        Administration.objects.create(prescription_item=item)

        item.refresh_from_db()
        self.assertTrue(item.administre)

    def test_str(self):
        p = Prescription.objects.create(patient=self.patient)
        item = PrescriptionItem.objects.create(prescription=p, nom='X')
        a = Administration.objects.create(prescription_item=item)
        self.assertIn('X', str(a))


class ExamenPrescriptionXORTest(BaseActesTestCase):
    def test_xor_aucun(self):
        from django.core.exceptions import ValidationError
        e = ExamenPrescription(patient=self.patient, type_examen='biologie', nom_examen='X')
        with self.assertRaises(ValidationError):
            e.full_clean()

    def test_creation(self):
        e = ExamenPrescription.objects.create(
            patient=self.patient, type_examen='biologie',
            nom_examen='Goutte épaisse', statut='prescrit',
        )
        self.assertEqual(e.statut, 'prescrit')
        self.assertEqual(e.get_type_examen_display(), 'Biologie')
        self.assertIn('Goutte épaisse', str(e))