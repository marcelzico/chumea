"""Tests des vues web M10 — parcours."""
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from patients.models import Patient
from referentiels.models import Hopital, Service, StatutLit
from consultations.models import Visite

from parcours.models import Admission, EpisodeATU, Hospitalisation, Lit

User = get_user_model()


class BaseViewTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username='u', password='p')
        cls.hopital = Hopital.objects.create(nom='CHU', code='CHU')
        cls.service = Service.objects.create(hopital=cls.hopital, nom='Pédiatrie', code='PED')
        cls.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001',
            nom='Rakoto', prenom='Jean', genre='M', date_naissance='2020-03-15',
        )
        cls.visite = Visite.objects.create(patient=cls.patient)

    def setUp(self):
        self.client.force_login(self.user)


class LoginRequiredTest(BaseViewTestCase):
    def test_atu_liste_requires_login(self):
        self.client.logout()
        r = self.client.get(reverse('parcours_web:atu_liste'))
        self.assertEqual(r.status_code, 302)

    def test_admission_liste_requires_login(self):
        self.client.logout()
        r = self.client.get(reverse('parcours_web:admission_liste'))
        self.assertEqual(r.status_code, 302)


class EpisodeATUViewsTest(BaseViewTestCase):
    def test_create(self):
        r = self.client.post(reverse('parcours_web:atu_create'), {
            'visite': self.visite.pk,
            'date_heure_arrivee': '2026-03-15T08:30',
            'mode_arrivee': 'spontane',
            'statut_episode': 'en_cours',
            'triage': 'orange',
            'decision': 'hospitalisation',
            'patient_anonyme': False,
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(EpisodeATU.objects.count(), 1)
        ep = EpisodeATU.objects.first()
        self.assertEqual(ep.cree_par, self.user)

    def test_create_anonyme(self):
        r = self.client.post(reverse('parcours_web:atu_create'), {
            'patient_anonyme': True,
            'date_heure_arrivee': '2026-03-15T08:30',
            'statut_episode': 'en_cours',
        })
        self.assertEqual(r.status_code, 302)
        ep = EpisodeATU.objects.first()
        self.assertTrue(ep.patient_anonyme)
        self.assertIsNone(ep.visite)

    def test_clore(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        r = self.client.post(reverse('parcours_web:atu_clore', args=[ep.pk]))
        self.assertEqual(r.status_code, 302)
        ep.refresh_from_db()
        self.assertEqual(ep.statut_episode, 'cloture')

    def test_audio_upload(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        audio = SimpleUploadedFile('test.webm', b'fake audio', content_type='audio/webm')
        r = self.client.post(
            reverse('parcours_web:atu_audio_upload', args=[ep.pk]),
            {'audio': audio},
        )
        self.assertEqual(r.status_code, 200)
        ep.refresh_from_db()
        self.assertTrue(ep.enregistrement)


class AdmissionViewsTest(BaseViewTestCase):
    def test_create_avec_atu(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        r = self.client.post(reverse('parcours_web:admission_create'), {
            'patient': self.patient.pk,
            'episode_atu': ep.pk,
            'date_heure_admission': '2026-03-15T10:00',
            'type_admission': 'hospitalisation',
            'statut': 'brouillon',
        })
        self.assertEqual(r.status_code, 302)
        ad = Admission.objects.first()
        self.assertEqual(ad.episode_atu, ep)

    def test_create_sans_atu(self):
        r = self.client.post(reverse('parcours_web:admission_create'), {
            'patient': self.patient.pk,
            'date_heure_admission': '2026-03-15T10:00',
            'type_admission': 'atu',
            'statut': 'brouillon',
        })
        self.assertEqual(r.status_code, 302)
        self.assertIsNone(Admission.objects.first().episode_atu)

    def test_valider(self):
        ad = Admission.objects.create(patient=self.patient)
        r = self.client.post(reverse('parcours_web:admission_valider', args=[ad.pk]))
        self.assertEqual(r.status_code, 302)
        ad.refresh_from_db()
        self.assertEqual(ad.statut, 'valide')
        self.assertEqual(ad.id_utilisateur_validateur, self.user)


class HospitalisationViewsTest(BaseViewTestCase):
    def test_sortir(self):
        ad = Admission.objects.create(patient=self.patient)
        h = Hospitalisation.objects.create(admission=ad, patient=self.patient)
        r = self.client.post(reverse('parcours_web:hospitalisation_sortir', args=[h.pk]))
        self.assertEqual(r.status_code, 302)
        h.refresh_from_db()
        self.assertIsNotNone(h.date_heure_sortie)

    def test_creation_duas_lit(self):
        ad = Admission.objects.create(patient=self.patient)
        r = self.client.post(
            reverse('parcours_web:hospitalisation_create_from_admission', args=[ad.pk]),
            {
                'admission': ad.pk,
                'patient': self.patient.pk,
                'date_heure_entree': '2026-03-15T11:00',
            },
        )
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Hospitalisation.objects.count(), 1)


class LitViewsTest(BaseViewTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.statut_libre = StatutLit.objects.create(code='LIBRE', libelle='Libre', statut='libre')

    def test_create(self):
        r = self.client.post(reverse('parcours_web:lit_create'), {
            'service': self.service.pk,
            'numero_lit': '101A',
            'statut': self.statut_libre.pk,
        })
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Lit.objects.count(), 1)

