from datetime import date, timedelta

from django.test import TestCase

from apps.geographie.models import Province, Region, District, Commune, Fokontany
from .models import Patient, PersonneContacter, DocumentPatient


class PatientTests(TestCase):

    def test_creation_et_numero_auto(self):
        p = Patient.objects.create(
            nom='Rakoto', prenom='Jean', genre='M', date_naissance=date(2020, 1, 1),
        )
        self.assertTrue(p.numero_patient.startswith('PAT-'))
        self.assertIsNotNone(p.id)

    def test_str_et_nom_complet(self):
        p = Patient.objects.create(nom='rakoto', prenom='Jean', genre='M', date_naissance=date(2020, 5, 5))
        self.assertIn('RAKOTO Jean', p.nom_complet)
        self.assertIn(p.numero_patient, str(p))

    def test_age_et_age_mois(self):
        today = date.today()
        naissance = date(today.year - 3, today.month, today.day)
        p = Patient(nom='X', prenom='Y', genre='F', date_naissance=naissance)
        self.assertEqual(p.age, 3)
        self.assertEqual(p.age_mois, 36)

    def test_unicite_identite(self):
        data = dict(nom='Rakoto', prenom='Jean', genre='M', date_naissance=date(2020, 1, 1))
        Patient.objects.create(**data)
        with self.assertRaises(Exception):
            Patient.objects.create(**data)

    def test_recherche_doublon(self):
        Patient.objects.create(nom='Rakoto', prenom='Jean', genre='M', date_naissance=date(2020, 1, 1))
        Patient.objects.create(nom='Rabe', prenom='Paul', genre='M', date_naissance=date(2021, 1, 1))
        qs = Patient.objects.rechercher(nom='Rak')
        self.assertEqual(qs.count(), 1)
        qs2 = Patient.objects.rechercher(nom='R')
        self.assertEqual(qs2.count(), 2)

    def test_fokontany_commune_coherence(self):
        prov = Province.objects.create(nom='T', code='T')
        reg = Region.objects.create(province=prov, nom='R', code='R')
        dist = District.objects.create(region=reg, nom='D', code='D')
        c1 = Commune.objects.create(district=dist, nom='C1', code='C1')
        c2 = Commune.objects.create(district=dist, nom='C2', code='C2')
        fkt = Fokontany.objects.create(commune=c1, nom='F', code='F')
        p = Patient(
            nom='A', prenom='B', genre='M', date_naissance=date(2020, 1, 1),
            commune=c2, fokontany=fkt,
        )
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            p.clean()

    def test_contact_et_document(self):
        p = Patient.objects.create(nom='X', prenom='Y', genre='M', date_naissance=date(2020, 1, 1))
        c = PersonneContacter.objects.create(patient=p, nom='Père', relation='pere', principal=True)
        d = DocumentPatient.objects.create(patient=p, titre='Acte naissance', contexte='admission')
        self.assertEqual(p.contacts.count(), 1)
        self.assertEqual(p.documents.count(), 1)
        self.assertIn(p.numero_patient, str(c))
        self.assertIn(p.numero_patient, str(d))

    def test_soft_delete_patient(self):
        p = Patient.objects.create(nom='Z', prenom='W', genre='F', date_naissance=date(2020, 1, 1))
        pid = p.id
        p.delete()
        self.assertFalse(Patient.objects.filter(id=pid).exists())
        self.assertTrue(Patient.all_objects.filter(id=pid).exists())
    
