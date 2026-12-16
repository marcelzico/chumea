from django.contrib import admin

from core.admin import BaseModelAdmin
from .models import Grossesse, Accouchement


@admin.register(Grossesse)
class GrossesseAdmin(BaseModelAdmin):
    list_display = ('patient', 'gravida', 'parite', 'cpn_debut', 'conclusion', 'is_deleted')
    list_filter = ('conclusion', 'leucorrhee_traitee', 'prise_faf', 'prise_tabac', 'prise_alcool')
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom')
    autocomplete_fields = ('patient',)
    readonly_fields = ('created_at', 'updated_at', 'deleted_at')


@admin.register(Accouchement)
class AccouchementAdmin(BaseModelAdmin):
    list_display = ('patient', 'voie', 'mode_accouchement', 'terme', 'poids_naissance', 'apgar_indice', 'is_deleted')
    list_filter = ('voie', 'terme', 'trophie', 'presentation', 'mode_accouchement')
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom')
    autocomplete_fields = ('patient',)
    readonly_fields = ('created_at', 'updated_at', 'deleted_at')

