from datetime import date

from django.test import TestCase

from patients.models import Patient
from developpement.models import (
    DeveloppementPsychomoteur, DeveloppementLangage,
    DeveloppementStaturoPonderal, TannerGarcon, TannerGarconPoilsPubiens,
    TannerFille, TannerFilleMenarche,
)


def _patient(numero='PAT-TEST-300001', nom='Randria', prenom='Soa', genre='F'):
    return Patient.objects.create(
        numero_patient=numero, nom=nom, prenom=prenom,
        genre=genre, date_naissance=date(2018, 3, 15),
    )


class DPMModelTest(TestCase):
    def setUp(self):
        self.patient = _patient()

    def test_creation_et_sous_domaines(self):
        d = DeveloppementPsychomoteur.objects.create(
            patient=self.patient, date_evaluation=date(2025, 1, 10), conclusion='normal',
        )
        langage = DeveloppementLangage.objects.create(dpm=d, reponses={'0-3_mois': ['gazouillis']})
        self.assertEqual(DeveloppementPsychomoteur.objects.count(), 1)
        self.assertEqual(langage.reponses['0-3_mois'], ['gazouillis'])
        self.assertIn(self.patient.numero_patient, str(d))

    def test_one_to_one_langage(self):
        d = DeveloppementPsychomoteur.objects.create(patient=self.patient, date_evaluation=date(2025, 1, 10))
        DeveloppementLangage.objects.create(dpm=d)
        # Un 2e OneToOne doit échouer
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            DeveloppementLangage.objects.create(dpm=d)


class StaturoModelTest(TestCase):
    def setUp(self):
        self.patient = _patient(numero='PAT-TEST-300002', genre='M')

    def test_imc_auto(self):
        m = DeveloppementStaturoPonderal.objects.create(
            patient=self.patient, date_mesure=date(2025, 1, 10),
            poids=15.0, taille=100.0,
        )
        # IMC = 15 / 1^2 = 15.0
        self.assertAlmostEqual(m.imc, 15.0, places=1)

    def test_z_scores_sans_lms(self):
        """Sans CSV LMS, les Z-scores restent None mais pas d'erreur."""
        m = DeveloppementStaturoPonderal.objects.create(
            patient=self.patient, date_mesure=date(2025, 1, 10),
            poids=15.0, taille=100.0,
        )
        self.assertIsNone(m.z_poids_age)
        self.assertIsNone(m.z_taille_age)


class TannerModelTest(TestCase):
    def setUp(self):
        self.patient = _patient(numero='PAT-TEST-300003', genre='M')

    def test_creation_avec_sous_domaines(self):
        t = TannerGarcon.objects.create(patient=self.patient, date_evaluation=date(2025, 2, 1))
        p = TannerGarconPoilsPubiens.objects.create(tanner=t, reponses={'1': ['aucun_poil']})
        self.assertEqual(TannerGarcon.objects.count(), 1)
        self.assertEqual(p.reponses['1'], ['aucun_poil'])

    def test_tanner_fille_menarche(self):
        patient_f = _patient(numero='PAT-TEST-300004', genre='F')
        t = TannerFille.objects.create(patient=patient_f, date_evaluation=date(2025, 2, 1))
        m = TannerFilleMenarche.objects.create(tanner=t, menarche='oui', date_menarche=date(2024, 9, 15))
        self.assertEqual(m.menarche, 'oui')
        self.assertEqual(m.date_menarche, date(2024, 9, 15))

