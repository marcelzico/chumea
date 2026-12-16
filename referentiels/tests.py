from django.test import TestCase

from .models import Hopital, Service, Chambre


class ReferentielsTests(TestCase):

    def test_create_hopital_and_service(self):
        h = Hopital.objects.create(nom='CHU Mère-Enfant', code='CHUMEA')
        s = Service.objects.create(hopital=h, nom='Pédiatrie', code='PED')
        self.assertEqual(str(s), f"Pédiatrie (CHUMEA)")
        self.assertEqual(h.services.count(), 1)

    def test_unique_service_code_par_hopital(self):
        h = Hopital.objects.create(nom='H1', code='H1')
        Service.objects.create(hopital=h, nom='A', code='A')
        with self.assertRaises(Exception):
            Service.objects.create(hopital=h, nom='B', code='A')

