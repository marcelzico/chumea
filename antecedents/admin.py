from django.contrib import admin

from core.admin import BaseModelAdmin

from .models import (
    AntecedentMedical, AntecedentChirurgical,
    AntecedentFamilial, MaladieChronique, Allergie,
)


class _CreeParReadonlyMixin:
    readonly_fields = ('cree_par', 'created_at', 'updated_at')


@admin.register(AntecedentMedical)
class AntecedentMedicalAdmin(_CreeParReadonlyMixin, BaseModelAdmin):
    list_display = ('patient', 'apercu_contexte', 'date_periode', 'date_approximatif', 'duree', 'cree_par', 'is_deleted')
    list_filter = ('date_approximatif', 'is_deleted')
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom', 'contexte', 'duree')
    autocomplete_fields = ('patient',)
    date_hierarchy = 'date_periode'

    @admin.display(description='Pathologie / contexte')
    def apercu_contexte(self, obj):
        if not obj.contexte:
            return '—'
        return (obj.contexte[:60] + '…') if len(obj.contexte) > 60 else obj.contexte

    def save_model(self, request, obj, form, change):
        if not obj.cree_par_id:
            obj.cree_par = request.user
        super().save_model(request, obj, form, change)


@admin.register(AntecedentChirurgical)
class AntecedentChirurgicalAdmin(_CreeParReadonlyMixin, BaseModelAdmin):
    list_display = (
        'patient', 'apercu_contexte', 'date_periode',
        'date_approximatif', 'duree', 'cree_par', 'is_deleted',
    )
    list_filter = ('date_approximatif', 'is_deleted')
    search_fields = (
        'patient__numero_patient', 'patient__nom',
        'contexte', 'indication', 'duree',
    )
    autocomplete_fields = ('patient',)
    date_hierarchy = 'date_periode'

    @admin.display(description='Détails de la chirurgie')
    def apercu_contexte(self, obj):
        if not obj.contexte:
            return '—'
        return (obj.contexte[:60] + '…') if len(obj.contexte) > 60 else obj.contexte

    def save_model(self, request, obj, form, change):
        if not obj.cree_par_id:
            obj.cree_par = request.user
        super().save_model(request, obj, form, change)


@admin.register(AntecedentFamilial)
class AntecedentFamilialAdmin(_CreeParReadonlyMixin, BaseModelAdmin):
    list_display = ('patient', 'rang_fratrie', 'cree_par', 'is_deleted')
    list_filter = ('is_deleted',)
    search_fields = ('patient__numero_patient', 'patient__nom', 'rang_fratrie')
    autocomplete_fields = ('patient',)

    def save_model(self, request, obj, form, change):
        if not obj.cree_par_id:
            obj.cree_par = request.user
        super().save_model(request, obj, form, change)


@admin.register(MaladieChronique)
class MaladieChroniqueAdmin(_CreeParReadonlyMixin, BaseModelAdmin):     # ← hérite du mixin
    list_display = ('patient', 'pathologie', 'connu_depuis', 'cree_par', 'is_deleted')  # ← +cree_par
    list_filter = ('is_deleted',)
    search_fields = ('patient__numero_patient', 'patient__nom', 'pathologie')
    autocomplete_fields = ('patient',)
    date_hierarchy = 'connu_depuis'

    def save_model(self, request, obj, form, change):                  # ← AJOUT
        if not obj.cree_par_id:
            obj.cree_par = request.user
        super().save_model(request, obj, form, change)


@admin.register(Allergie)
class AllergieAdmin(_CreeParReadonlyMixin, BaseModelAdmin):
    list_display = ('patient', 'allergene', 'classification', 'gravite', 'statut', 'is_deleted')
    list_filter = ('classification', 'gravite', 'statut', 'is_deleted')
    search_fields = ('patient__numero_patient', 'patient__nom', 'allergene')
    autocomplete_fields = ('patient',)

    def save_model(self, request, obj, form, change):
        if not obj.cree_par_id:
            obj.cree_par = request.user
        super().save_model(request, obj, form, change)
    
