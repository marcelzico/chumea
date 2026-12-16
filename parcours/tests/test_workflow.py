"""Tests des workflows M10 — parcours."""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from patients.models import Patient
from referentiels.models import Chambre, Hopital, Service, StatutLit
from consultations.models import Visite

from parcours.models import (
    Admission, EpisodeATU, Hospitalisation, Lit, MouvementPatient, Sortie,
)


class BaseWorkflowTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hopital = Hopital.objects.create(nom='CHU', code='CHU')
        cls.service = Service.objects.create(hopital=cls.hopital, nom='Pédiatrie', code='PED')
        cls.chambre = Chambre.objects.create(service=cls.service, numero='101', capacite=2)
        cls.statut_libre = StatutLit.objects.create(code='LIBRE', libelle='Libre', statut='libre')
        cls.statut_occupe = StatutLit.objects.create(code='OCCUPE', libelle='Occupé', statut='occupe')
        cls.patient = Patient.objects.create(
            numero_patient='PAT-2026-000001',
            nom='Rakoto', prenom='Jean', genre='M', date_naissance='2020-03-15',
        )
        cls.visite = Visite.objects.create(patient=cls.patient)


class EpisodeATUWorkflowTest(BaseWorkflowTestCase):
    def test_clore(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        self.assertEqual(ep.statut_episode, 'en_cours')
        ep.clore()
        ep.refresh_from_db()
        self.assertEqual(ep.statut_episode, 'cloture')
        self.assertIsNotNone(ep.date_heure_cloture)

    def test_clore_idempotent(self):
        ep = EpisodeATU.objects.create(visite=self.visite)
        ep.clore()
        date1 = ep.date_heure_cloture
        ep.clore()
        ep.refresh_from_db()
        self.assertEqual(ep.date_heure_cloture, date1)


class AdmissionWorkflowTest(BaseWorkflowTestCase):
    def test_valider(self):
        ad = Admission.objects.create(patient=self.patient)
        self.assertEqual(ad.statut, 'brouillon')
        ad.valider()
        ad.refresh_from_db()
        self.assertEqual(ad.statut, 'valide')
        self.assertIsNotNone(ad.date_heure_validation)

    def test_valider_idempotent(self):
        ad = Admission.objects.create(patient=self.patient)
        ad.valider()
        date1 = ad.date_heure_validation
        ad.valider()
        ad.refresh_from_db()
        self.assertEqual(ad.date_heure_validation, date1)


class HospitalisationWorkflowTest(BaseWorkflowTestCase):
    def test_sortir_libere_lit(self):
        ad = Admission.objects.create(patient=self.patient)
        lit = Lit.objects.create(
            service=self.service, chambre=self.chambre,
            numero_lit='101A', statut=self.statut_occupe,
        )
        h = Hospitalisation.objects.create(
            admission=ad, patient=self.patient, lit=lit,
        )
        self.assertIsNone(h.date_heure_sortie)
        h.sortir()
        h.refresh_from_db()
        self.assertIsNotNone(h.date_heure_sortie)
        self.assertFalse(h.est_active())
        lit.refresh_from_db()
        self.assertEqual(lit.statut.statut, 'libre')

    def test_sortir_idempotent(self):
        ad = Admission.objects.create(patient=self.patient)
        h = Hospitalisation.objects.create(admission=ad, patient=self.patient)
        h.sortir()
        date1 = h.date_heure_sortie
        h.sortir()
        h.refresh_from_db()
        self.assertEqual(h.date_heure_sortie, date1)

    def test_duree_sejour(self):
        ad = Admission.objects.create(patient=self.patient)
        h = Hospitalisation.objects.create(
            admission=ad, patient=self.patient,
            date_heure_entree=timezone.now() - timedelta(hours=5),
        )
        duree = h.duree_sejour
        self.assertGreaterEqual(duree.total_seconds(), 5 * 3600 - 60)


class MouvementWorkflowTest(BaseWorkflowTestCase):
    def test_mouvement_lib_ancien_lit(self):
        ad = Admission.objects.create(patient=self.patient)
        lit_ancien = Lit.objects.create(
            service=self.service, numero_lit='L1', statut=self.statut_occupe,
        )
        lit_nouveau = Lit.objects.create(
            service=self.service, numero_lit='L2', statut=self.statut_libre,
        )
        h = Hospitalisation.objects.create(
            admission=ad, patient=self.patient, lit=lit_ancien,
        )
        MouvementPatient.objects.create(
            hospitalisation=h, type_mouvement='transfert_lit',
            ancien_lit=lit_ancien, nouveau_lit=lit_nouveau,
        )
        lit_ancien.refresh_from_db()
        lit_nouveau.refresh_from_db()
        h.refresh_from_db()
        self.assertEqual(lit_ancien.statut.statut, 'libre')
        self.assertEqual(lit_nouveau.statut.statut, 'occupe')
        self.assertEqual(h.lit, lit_nouveau)


class SortieWorkflowTest(BaseWorkflowTestCase):
    def test_sortie_cloture_hospitalisation(self):
        ad = Admission.objects.create(patient=self.patient)
        lit = Lit.objects.create(
            service=self.service, numero_lit='L1', statut=self.statut_occupe,
        )
        h = Hospitalisation.objects.create(
            admission=ad, patient=self.patient, lit=lit,
        )
        self.assertIsNone(h.date_heure_sortie)
        Sortie.objects.create(
            patient=self.patient, hospitalisation=h, admission=ad,
            type_sortie='guerison',
        )
        h.refresh_from_db()
        lit.refresh_from_db()
        self.assertIsNotNone(h.date_heure_sortie)
        self.assertEqual(lit.statut.statut, 'libre')
