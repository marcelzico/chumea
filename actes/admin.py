"""
Admin M11 — actes.
"""
from django.contrib import admin

from core.admin import BaseModelAdmin

from .models import Administration, ExamenPrescription, Prescription, PrescriptionItem


# ╔════════════════════════════════════════════════════════════╗
# ║  INLINES                                                   ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionItemInline(admin.TabularInline):
    model = PrescriptionItem
    extra = 0
    fields = (
        'type', 'nom', 'forme_galenique', 'dosage',
        'administration_route', 'frequence', 'duree', 'administre',
    )


class AdministrationInline(admin.TabularInline):
    model = Administration
    extra = 0
    fields = ('date_administration', 'id_professionnel', 'notes')


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION                                              ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Prescription)
class PrescriptionAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'version', 'type_ajustement', 'date_heure',
        'episode_atu', 'hospitalisation',
    )
    list_filter = ('type_ajustement',)
    search_fields = ('patient__numero_patient', 'patient__nom')
    date_hierarchy = 'date_heure'
    autocomplete_fields = ('patient', 'episode_atu', 'hospitalisation', 'id_prescripteur')
    inlines = [PrescriptionItemInline]


@admin.register(PrescriptionItem)
class PrescriptionItemAdmin(BaseModelAdmin):
    list_display = ('nom', 'prescription', 'type', 'dosage', 'administre')
    list_filter = ('type', 'administre')
    search_fields = ('nom',)
    inlines = [AdministrationInline]


@admin.register(Administration)
class AdministrationAdmin(BaseModelAdmin):
    list_display = ('prescription_item', 'date_administration', 'id_professionnel')
    date_hierarchy = 'date_administration'


# ╔════════════════════════════════════════════════════════════╗
# ║  EXAMEN PRESCRIPTION                                       ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(ExamenPrescription)
class ExamenPrescriptionAdmin(BaseModelAdmin):
    list_display = (
        'nom_examen', 'patient', 'type_examen', 'statut',
        'date_heure_prescription', 'date_validation',
    )
    list_filter = ('type_examen', 'statut')
    search_fields = ('nom_examen', 'patient__numero_patient', 'patient__nom')
    date_hierarchy = 'date_heure_prescription'
    autocomplete_fields = ('patient', 'episode_atu', 'hospitalisation', 'id_prescripteur', 'id_professionnel_validateur')
    readonly_fields = ('date_validation',)
    fieldsets = (
        ("Identification", {
            'fields': ('patient', 'episode_atu', 'hospitalisation', 'type_examen',
                       'nom_examen', 'nom_examen_autre', 'motif'),
        }),
        ("Prescription", {
            'fields': ('date_heure_prescription', 'id_prescripteur', 'service_destinataire', 'statut'),
        }),
        ("Résultat", {
            'fields': ('resultat', 'unite', 'valeurs_reference',
                       'date_realisation', 'date_validation',
                       'id_professionnel_validateur', 'interpretation', 'conclusion',
                       'document_associe'),
        }),
    )




