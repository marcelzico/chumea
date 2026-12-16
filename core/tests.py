import uuid

from django.test import TestCase
from django.utils import timezone

from .models import BaseModel


class DummyModel(BaseModel):
    class Meta:
        app_label = 'core'


class CoreBaseModelTests(TestCase):
    """Tests directs sur BaseModel (via un modèle concret)."""

    def test_uuid_pk_auto(self):
        # BaseModel étant abstrait, on teste via les modèles concrets du socle.
        from apps.geographie.models import Province
        p = Province.objects.create(nom='Test Province')
        self.assertIsInstance(p.id, uuid.UUID)
        self.assertIsNotNone(p.created_at)
        self.assertIsNotNone(p.updated_at)

    def test_soft_delete(self):
        from apps.geographie.models import Province
        p = Province.objects.create(nom='À supprimer')
        pid = p.id
        p.delete()
        self.assertTrue(Province.all_objects.filter(id=pid).exists())
        self.assertFalse(Province.objects.filter(id=pid).exists())

    def test_restore(self):
        from apps.geographie.models import Province
        p = Province.objects.create(nom='À restaurer')
        p.delete()
        p.restore()
        self.assertTrue(Province.objects.filter(id=p.id).exists())

    def test_xor_constraint(self):
        from apps.core.utils import xor_constraint
        from django.core.exceptions import ValidationError

        class Dummy:
            a = 1
            b = None

        validator = xor_constraint('a', 'b')
        validator(Dummy())  # doit passer
        d = Dummy()
        d.b = 2
        with self.assertRaises(ValidationError):
            validator(d)

