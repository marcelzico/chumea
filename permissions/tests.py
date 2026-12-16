from django.test import TestCase

from utilisateur.models import Profil
from referentiels.models import Module, Action
from .models import DroitAcces


class DroitAccesTests(TestCase):

    def test_create_and_unique(self):
        p = Profil.objects.create(code='medecin', libelle='Médecin')
        m = Module.objects.create(code='patients', nom='Patients')
        a = Action.objects.create(code='lire', nom='Lire')
        d = DroitAcces.objects.create(profil=p, module=m, action=a, autorise=True)
        self.assertIn('autorisé', str(d))
        with self.assertRaises(Exception):
            DroitAcces.objects.create(profil=p, module=m, action=a)
    
