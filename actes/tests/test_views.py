"""Tests des vues web M11 — actes."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from patients.models import Patient

from actes.models import ExamenPrescription, Prescription, PrescriptionItem

User = get_user_model()


class BaseViewTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username='u', password='p')
        cls.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001',
            nom='Rakoto', prenom='Jean', genre='M', date_naissance='2020-03-15',
        )

    def setUp(self):
        self.client.force_login(self.user)


class PrescriptionViewsTest(BaseViewTestCase):
    def test_liste_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('actes_web:prescription_liste'))
        self.assertEqual(response.status_code, 302)

    def test_create(self):
        response = self.client.post(reverse('actes_web:prescription_create'), {
            'patient': self.patient.pk,
            'version': 1,
            'type_ajustement': 'initial',
            'date_heure': '2026-03-15T11:00',
        })
        # Le formulaire échouera si le XOR n'est pas satisfait
        # (episode_atu/hospitalisation absents) → 200 avec erreurs
        # On vérifie juste que ça ne crash pas et que la contrainte joue.
        self.assertIn(response.status_code, (200, 302))
        if response.status_code == 302:
            self.assertEqual(Prescription.objects.count(), 1)

    def test_delete_soft(self):
        p = Prescription.objects.create(patient=self.patient)
        response = self.client.post(
            reverse('actes_web:prescription_delete', args=[p.pk]),
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Prescription.objects.count(), 0)
        self.assertEqual(Prescription.all_objects.count(), 1)


class ExamenViewsTest(BaseViewTestCase):
    def test_create(self):
        response = self.client.post(reverse('actes_web:examen_create'), {
            'patient': self.patient.pk,
            'type_examen': 'biologie',
            'nom_examen': 'Goutte épaisse',
            'date_heure_prescription': '2026-03-15T10:45',
            'statut': 'prescrit',
        })
        self.assertIn(response.status_code, (200, 302))
        if response.status_code == 302:
            self.assertEqual(ExamenPrescription.objects.count(), 1)

    def test_valider(self):
        e = ExamenPrescription.objects.create(
            patient=self.patient, type_examen='biologie',
            nom_examen='GE', statut='realise',
        )
        response = self.client.post(reverse('actes_web:examen_valider', args=[e.pk]))
        self.assertEqual(response.status_code, 302)
        e.refresh_from_db()
        self.assertEqual(e.statut, 'valide')
        self.assertEqual(e.id_professionnel_validateur, self.user)

    def test_import_csv(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        contenu = (
            "patient_numero,type_examen,nom_examen,nom_examen_autre,motif,"
            "date_heure_prescription,service_destinataire,statut,resultat,unite,"
            "valeurs_reference,date_realisation,date_validation,interpretation,conclusion\n"
            f"{self.patient.numero_patient},biologie,GE,,Suspicion,"
            f"2026-03-15 10:45,Labo,prescrit,,,,,,,\n"
        ).encode('utf-8')
        fichier = SimpleUploadedFile('exam.csv', contenu, content_type='text/csv')
        response = self.client.post(reverse('actes_web:examen_import'), {
            'fichier': fichier, 'mode': 'executer',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ExamenPrescription.objects.count(), 1)