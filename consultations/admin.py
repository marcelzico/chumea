"""
Admin M12 — consultations.
"""
from django.contrib import admin

from core.admin import BaseModelAdmin

from .models import SuiviPostHospitalisation, Visite


@admin.register(Visite)
class VisiteAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'date', 'type_visite', 'statut',
        'id_medecin', 'decision',
    )
    list_filter = ('type_visite', 'statut', 'decision')
    search_fields = (
        'patient__numero_patient', 'patient__nom', 'patient__prenom',
        'raison', 'conclusion',
    )
    date_hierarchy = 'date'
    # autocomplete_fields = ('patient', 'id_medecin')


@admin.register(SuiviPostHospitalisation)
class SuiviPostHospitalisationAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'date_heure', 'type_suivi', 'statut',
        'hospitalisation', 'id_professionnel',
    )
    list_filter = ('type_suivi', 'statut')
    search_fields = (
        'patient__numero_patient', 'patient__nom', 'motif',
    )
    date_hierarchy = 'date_heure'
    # autocomplete_fields = (
    #     'patient', 'hospitalisation', 'observation_medicale', 'id_professionnel',
    # )


