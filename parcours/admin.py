"""
Admin M10 — hérite de core.admin.BaseModelAdmin (soft delete, all_objects).
"""
from django.contrib import admin

from core.admin import BaseModelAdmin

from .models import (
    Admission, Deces, EpisodeATU, Hospitalisation,
    Lit, MouvementPatient, Sortie, Unite,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  INLINES                                                   ║
# ╚════════════════════════════════════════════════════════════╝

class MouvementPatientInline(admin.TabularInline):
    model = MouvementPatient
    extra = 0
    fields = ('type_mouvement', 'date_heure', 'ancien_lit', 'nouveau_lit', 'motif')


class HospitalisationInline(admin.TabularInline):
    model = Hospitalisation
    extra = 0
    fields = ('date_heure_entree', 'service', 'lit', 'date_heure_sortie')
    show_change_link = True


# ╔════════════════════════════════════════════════════════════╗
# ║  UNITE                                                     ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Unite)
class UniteAdmin(BaseModelAdmin):
    list_display = ('nom', 'service', 'code')
    list_filter = ('service',)
    search_fields = ('nom', 'code', 'service__nom')


# ╔════════════════════════════════════════════════════════════╗
# ║  EPISODE ATU                                               ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(EpisodeATU)
class EpisodeATUAdmin(BaseModelAdmin):
    list_display = (
        'date_heure_arrivee', 'triage', 'statut_episode',
        'mode_arrivee', 'patient_anonyme', 'date_heure_cloture',
    )
    list_filter = ('statut_episode', 'triage', 'mode_arrivee', 'patient_anonyme')
    search_fields = (
        'visite__patient__numero_patient', 'visite__patient__nom',
        'raison', 'action',
    )
    readonly_fields = ('date_heure_cloture',)
    date_hierarchy = 'date_heure_arrivee'
    autocomplete_fields = ('visite', 'cree_par')


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMISSION                                                 ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Admission)
class AdmissionAdmin(BaseModelAdmin):
    list_display = (
        'numero_admission', 'patient', 'type_admission', 'statut',
        'service', 'date_heure_admission', 'date_heure_validation',
    )
    list_filter = ('statut', 'type_admission', 'service')
    search_fields = (
        'numero_admission', 'patient__numero_patient',
        'patient__nom', 'patient__prenom',
    )
    readonly_fields = ('date_heure_validation', 'numero_admission')
    date_hierarchy = 'date_heure_admission'
    autocomplete_fields = ('patient', 'episode_atu', 'diagnostic_initial', 'service', 'unite')
    inlines = [HospitalisationInline]
    fieldsets = (
        ("Identification", {
            'fields': ('numero_admission', 'patient', 'episode_atu',
                       'type_admission', 'statut'),
        }),
        ("Orientation médicale", {
            'fields': ('diagnostic_initial', 'service', 'unite', 'motif_admission'),
        }),
        ("Dates", {
            'fields': ('date_heure_admission', 'date_heure_validation'),
        }),
        ("Validation", {
            'fields': ('id_utilisateur_enregistreur', 'id_utilisateur_validateur',
                       'id_medecin_demandeur'),
        }),
    )


# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION                                           ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Hospitalisation)
class HospitalisationAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'admission', 'service', 'lit',
        'date_heure_entree', 'date_heure_sortie',
    )
    list_filter = ('service',)
    search_fields = (
        'patient__numero_patient', 'patient__nom',
        'admission__numero_admission',
    )
    readonly_fields = ('date_heure_sortie',)
    date_hierarchy = 'date_heure_entree'
    autocomplete_fields = ('patient', 'admission', 'service', 'unite', 'lit')
    inlines = [MouvementPatientInline]


# ╔════════════════════════════════════════════════════════════╗
# ║  LIT                                                       ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Lit)
class LitAdmin(BaseModelAdmin):
    list_display = ('numero_lit', 'service', 'chambre', 'statut', 'est_occupe')
    list_filter = ('service', 'statut')
    search_fields = ('numero_lit', 'service__nom')
    # autocomplete_fields = ('service', 'chambre', 'statut')


# ╔════════════════════════════════════════════════════════════╗
# ║  MOUVEMENT PATIENT                                         ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(MouvementPatient)
class MouvementPatientAdmin(BaseModelAdmin):
    list_display = ('type_mouvement', 'hospitalisation', 'date_heure',
                    'ancien_lit', 'nouveau_lit')
    list_filter = ('type_mouvement',)
    # autocomplete_fields = ('hospitalisation', 'ancien_lit', 'nouveau_lit')


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Sortie)
class SortieAdmin(BaseModelAdmin):
    list_display = ('patient', 'type_sortie', 'date_heure',
                    'hospitalisation', 'admission')
    list_filter = ('type_sortie',)
    search_fields = ('patient__numero_patient', 'patient__nom')
    # autocomplete_fields = ('patient', 'hospitalisation', 'admission')


# ╔════════════════════════════════════════════════════════════╗
# ║  DÉCÈS                                                     ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Deces)
class DecesAdmin(BaseModelAdmin):
    list_display = ('patient', 'date_heure_deces', 'cause_directe',
                    'type_cause', 'certificat_etabli')
    list_filter = ('type_cause', 'certificat_etabli', 'autopsie_demandee')
    search_fields = ('patient__numero_patient', 'patient__nom', 'cause_directe')
    date_hierarchy = 'date_heure_deces'
    # autocomplete_fields = ('patient', 'episode_atu', 'hospitalisation',
    #                        'id_medecin_constat', 'id_medecin_certificateur')
    
