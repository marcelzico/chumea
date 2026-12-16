import uuid

from django.db import models
from django.utils import timezone

from core.managers import ActiveManager, AllObjectsManager


class UUIDPrimaryKeyModel(models.Model):
    """Base abstraite : clé primaire UUID."""

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name='Identifiant',
    )

    class Meta:
        abstract = True


class TimeStampedModel(models.Model):
    """Base abstraite : horodatage création / modification."""

    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name='Créé le'
    )
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name='Modifié le'
    )

    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    """Base abstraite : suppression logique (soft delete)."""

    is_deleted = models.BooleanField(
        default=False, db_index=True, verbose_name='Supprimé'
    )
    deleted_at = models.DateTimeField(
        null=True, blank=True, verbose_name='Supprimé le'
    )

    objects = ActiveManager()
    all_objects = AllObjectsManager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False, hard=False):
        if hard:
            return super().delete(using=using, keep_parents=keep_parents)
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_deleted', 'deleted_at', 'updated_at']
                  if hasattr(self, 'updated_at') else ['is_deleted', 'deleted_at'])

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=['is_deleted', 'deleted_at'])

    def hard_delete(self, using=None, keep_parents=False):
        return super().delete(using=using, keep_parents=keep_parents)


class BaseModel(UUIDPrimaryKeyModel, TimeStampedModel, SoftDeleteModel):
    """Modèle de base commun à toutes les entités du socle CHUMEA."""

    class Meta:
        abstract = True
        ordering = ['-created_at']
    
