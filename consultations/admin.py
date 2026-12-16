from django.contrib import admin

from .models import Visite, SuiviPostHospitalisation


@admin.register(Visite)
class VisiteAdmin(admin.ModelAdmin):
    list_display = ('date', 'patient', 'type_visite', 'statut', 'id_medecin', 'decision')
    list_filter = ('statut', 'type_visite', 'decision')
    # autocomplete_fields = ('patient', 'observation_medicale', 'diagnostic', 'prescription')
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom', 'raison')
    ordering = ('-date', '-heure_debut')
    date_hierarchy = 'date'


@admin.register(SuiviPostHospitalisation)
class SuiviPostHospitalisationAdmin(admin.ModelAdmin):
    list_display = ('date_heure', 'patient', 'type_suivi', 'statut', 'id_professionnel')
    list_filter = ('statut', 'type_suivi')
    # autocomplete:fields = ('patient', 'hospitalisation', 'observation_medicale')
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom', 'motif')
    ordering = ('-date_heure',)
    date_hierarchy = 'date_heure'
    
