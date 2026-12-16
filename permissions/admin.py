from django.contrib import admin

from core.admin import BaseModelAdmin
from .models import DroitAcces


@admin.register(DroitAcces)
class DroitAccesAdmin(BaseModelAdmin):
    list_display = ('profil', 'module', 'action', 'autorise', 'portee', 'is_deleted')
    list_filter = ('autorise', 'portee', 'module', 'profil')
    search_fields = ('profil__libelle', 'module__code', 'action__code')
    autocomplete_fields = ('profil', 'module', 'action')

