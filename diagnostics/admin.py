"""
Admin M11 — diagnostics.
"""
from django.contrib import admin

from core.admin import BaseModelAdmin

from .models import DiagnosticAdmission, DiagnosticConsultation


@admin.register(DiagnosticConsultation)
class DiagnosticConsultationAdmin(BaseModelAdmin):
    list_display = ('libelle', 'patient', 'type', 'code_cim', 'statut', 'visite', 'date_diagnostic')
    list_filter = ('type', 'statut')
    search_fields = ('libelle', 'code_cim', 'patient__numero_patient', 'patient__nom')
    date_hierarchy = 'date_diagnostic'
    autocomplete_fields = ('patient', 'id_auteur')
    fieldsets = (
        ("Identification", {
            'fields': ('patient', 'visite', 'episode_atu', 'observation'),
        }),
        ("Diagnostic", {
            'fields': ('type', 'libelle', 'code_cim', 'problem_libelle',
                       'statut', 'date_diagnostic', 'id_auteur'),
        }),
    )


@admin.register(DiagnosticAdmission)
class DiagnosticAdmissionAdmin(BaseModelAdmin):
    list_display = ('libelle', 'patient', 'version', 'type', 'code_cim', 'statut', 'admission', 'date_diagnostic')
    list_filter = ('type', 'statut', 'version')
    search_fields = ('libelle', 'code_cim', 'patient__numero_patient', 'patient__nom', 'admission__numero_admission')
    date_hierarchy = 'date_diagnostic'
    autocomplete_fields = ('patient', 'id_auteur', 'admission', 'hospitalisation')
    fieldsets = (
        ("Identification", {
            'fields': ('patient', 'admission', 'hospitalisation', 'observation'),
        }),
        ("Diagnostic", {
            'fields': ('version', 'type', 'libelle', 'code_cim', 'problem_libelle',
                       'statut', 'date_diagnostic', 'id_auteur'),
        }),
    )


