"""
Admin M11 — diagnostics.
"""
from django.contrib import admin

from core.admin import BaseModelAdmin

from .models import Diagnostic


@admin.register(Diagnostic)
class DiagnosticAdmin(BaseModelAdmin):
    list_display = ('libelle', 'patient', 'type', 'code_cim', 'statut', 'date_diagnostic')
    list_filter = ('type', 'statut')
    search_fields = ('libelle', 'code_cim', 'patient__numero_patient', 'patient__nom')
    date_hierarchy = 'date_diagnostic'
    


