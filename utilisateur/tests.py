from django.test import TestCase, Client
from django.urls import reverse

from .models import Utilisateur


class UtilisateurTests(TestCase):

    def setUp(self):
        self.user = Utilisateur.objects.create_user(
            email='medecin@chumea.mg',
            password='motdepasse123',
            nom='Rakoto',
            prenom='Jean',
            profil_code='medecin',
        )

    def test_create_user(self):
        self.assertEqual(self.user.email, 'medecin@chumea.mg')
        self.assertTrue(self.user.check_password('motdepasse123'))
        self.assertEqual(self.user.nom_complet, 'Jean Rakoto')
        self.assertTrue(self.user.is_active)

    def test_str(self):
        self.assertEqual(str(self.user), 'Jean Rakoto <medecin@chumea.mg>')

    def test_login_view(self):
        c = Client()
        response = c.post(reverse('utilisateur:login'), {
            'username': 'medecin@chumea.mg',
            'password': 'motdepasse123',
        })
        self.assertEqual(response.status_code, 302)

    def test_soft_delete_user(self):
        uid = self.user.id
        self.user.delete()
        self.assertFalse(Utilisateur.objects.filter(id=uid).exists())
        self.assertTrue(Utilisateur.all_objects.filter(id=uid).exists())
    
