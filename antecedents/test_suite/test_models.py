from datetime import date

from django.test import TestCase

from patients.models import Patient
from antecedents.models import (
    AntecedentMedical, AntecedentChirurgical, AntecedentFamilial,
    MaladieChronique, Allergie,
)


class _PatientFixture:
    @staticmethod
    def creer():
        return Patient.objects.create(
            nom='Rakoto', prenom='Jean', genre='M',
            date_naissance=date(2010, 1, 1),
        )


class ModelTests(TestCase):
    def setUp(self):
        self.patient = _PatientFixture.creer()

    def test_antecedent_medical_str(self):
        obj = AntecedentMedical.objects.create(
            patient=self.patient,
            contexte='Paludisme à répétition',
        )
        self.assertIn(self.patient.numero_patient, str(obj))
        self.assertIn('Paludisme', str(obj))

    def test_antecedent_medical_date_approximatif(self):
        obj = AntecedentMedical.objects.create(
            patient=self.patient, contexte='Asthme',
            date_periode=date(2018, 1, 1), date_approximatif=True,
            duree='depuis 2018',
        )
        self.assertTrue(obj.date_approximatif)
        self.assertEqual(obj.duree, 'depuis 2018')

    def test_antecedent_chirurgical_str(self):
        obj = AntecedentChirurgical.objects.create(
            patient=self.patient,
            contexte='Appendicectomie par cœlioscopie',
            indication='Appendicite aiguë',
        )
        self.assertIn('Appendicectomie', str(obj))
                
    def test_antecedent_chirurgical_contexte_libre(self):
        obj = AntecedentChirurgical.objects.create(
            patient=self.patient,
            contexte='Césarienne en urgence code rouge',
        )
        self.assertEqual(obj.contexte, 'Césarienne en urgence code rouge')

    def test_antecedent_chirurgical_duree(self):
        obj = AntecedentChirurgical.objects.create(
            patient=self.patient, indication='Appendicite', duree='6 semaines',
        )
        self.assertEqual(obj.duree, '6 semaines')

    def test_antecedent_familial_champs(self):
        obj = AntecedentFamilial.objects.create(
            patient=self.patient,
            rang_fratrie='2e',
            etat_sante_ascendant_maternel='Mère hypertendue',
            etat_sante_ascendant_paternel='Père diabétique',
            tares_familiales=['diabete', 'hypertension'],
        )
        obj.refresh_from_db()
        self.assertEqual(obj.rang_fratrie, '2e')
        self.assertIn('hypertendue', obj.etat_sante_ascendant_maternel)
        self.assertIn('diabétique', obj.etat_sante_ascendant_paternel)
        self.assertEqual(obj.tares_familiales, ['diabete', 'hypertension'])

    def test_maladie_chronique_str(self):
        obj = MaladieChronique.objects.create(patient=self.patient, pathologie='Asthme')
        self.assertIn('Asthme', str(obj))

    def test_allergie_unicite_active(self):
        Allergie.objects.create(
            patient=self.patient, allergene='Pénicilline', statut='actif',
        )
        with self.assertRaises(Exception):
            Allergie.objects.create(
                patient=self.patient, allergene='Pénicilline', statut='actif',
            )

    def test_allergie_inactif_doublon_autorise(self):
        Allergie.objects.create(patient=self.patient, allergene='Pénicilline', statut='inactif')
        Allergie.objects.create(patient=self.patient, allergene='Pénicilline', statut='inactif')
        self.assertEqual(
            Allergie.objects.filter(patient=self.patient, allergene='Pénicilline').count(), 2,
        )

    def test_maladie_chronique_cree_par(self):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user = User.objects.create_user(
            email='test@chumea.mg', password='x',
            nom='Rakoto', prenom='Test',
        )
        obj = MaladieChronique.objects.create(
            patient=self.patient,
            pathologie='Diabète',
            cree_par=user,
        )
        self.assertEqual(obj.cree_par, user)
        
    def test_soft_delete(self):
        obj = MaladieChronique.objects.create(patient=self.patient, pathologie='Diabète')
        obj.delete()
        self.assertFalse(MaladieChronique.objects.filter(pk=obj.pk).exists())
        self.assertTrue(MaladieChronique.all_objects.filter(pk=obj.pk).exists())
        
