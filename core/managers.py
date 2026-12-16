from django.db import models


class ActiveManager(models.Manager):
    """Manager ne renvoyant que les objets non supprimés (soft delete)."""

    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class AllObjectsManager(models.Manager):
    """Manager renvoyant tous les objets, y compris supprimés."""

    def get_queryset(self):
        return super().get_queryset()