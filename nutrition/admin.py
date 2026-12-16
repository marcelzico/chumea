from django.contrib import admin

from core.admin import BaseModelAdmin
from .models import Allaitement, Alimentation, VaccinationPev, VaccinationHorsPev


@admin.register(Allaitement)
class AllaitementAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'type_allaitement', 'age_allaitement_maternel_exclusif',
        'age_diversification', 'age_sevrage', 'is_deleted',
    )
    list_filter = ('type_allaitement',)
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom')
    autocomplete_fields = ('patient',)
    readonly_fields = ('is_deleted', 'deleted_at', 'created_at', 'updated_at')


@admin.register(Alimentation)
class AlimentationAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'type_alimentation', 'conclusion', 'appetit',
        'frequence', 'is_deleted',
    )
    list_filter = ('conclusion', 'appetit', 'frequence')
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom')
    autocomplete_fields = ('patient',)
    readonly_fields = ('is_deleted', 'deleted_at', 'created_at', 'updated_at')


@admin.register(VaccinationPev)
class VaccinationPevAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'carnet_ref', 'bcg', 'sem_6', 'sem_10', 'sem_14',
        'mois_9', 'mois_15', 'conclusion', 'is_deleted',
    )
    list_filter = ('bcg', 'sem_6', 'sem_10', 'sem_14', 'mois_9', 'mois_15', 'conclusion')
    search_fields = ('patient__numero_patient', 'patient__nom', 'carnet_ref')
    autocomplete_fields = ('patient',)
    readonly_fields = ('is_deleted', 'deleted_at', 'created_at', 'updated_at')
    fieldsets = (
        ('Patient', {'fields': ('patient', 'carnet_ref', 'multiple_lieu', 'lieu')}),
        ('Naissance', {'fields': ('bcg', 'date_bcg', 'vpo_0', 'date_vpo_0')}),
        ('6 semaines', {'fields': ('sem_6', 'date_sem_6')}),
        ('10 semaines', {'fields': ('sem_10', 'date_sem_10')}),
        ('14 semaines', {'fields': ('sem_14', 'date_sem_14')}),
        ('9 mois', {'fields': ('mois_9', 'date_mois_9')}),
        ('15 mois', {'fields': ('mois_15', 'date_mois_15')}),
        ('Conclusion', {'fields': ('remarque', 'conclusion')}),
        ('Méta', {'fields': ('is_deleted', 'deleted_at', 'created_at', 'updated_at')}),
    )


@admin.register(VaccinationHorsPev)
class VaccinationHorsPevAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'vaccin', 'dose_recu', 'dose_total_prevu',
        'date', 'lieu', 'is_deleted',
    )
    list_filter = ('date',)
    search_fields = ('patient__numero_patient', 'vaccin', 'lieu', 'reference')
    autocomplete_fields = ('patient', 'cree_par')
    date_hierarchy = 'date'
    readonly_fields = ('is_deleted', 'deleted_at', 'created_at', 'updated_at')
