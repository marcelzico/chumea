from django.contrib import admin

from core.admin import BaseModelAdmin
from .models import Social


@admin.register(Social)
class SocialAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'nom_mere', 'nom_pere', 'statut_marital',
        'niveau_social', 'nombre_personnes', 'cuisine_dehors', 'is_deleted',
    )
    list_filter = ('statut_marital', 'type_maison', 'eau', 'niveau_social', 'eau_traitee', 'cuisine_dehors')
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom', 'nom_mere', 'nom_pere')
    autocomplete_fields = ('patient',)
    readonly_fields = ('created_at', 'updated_at', 'deleted_at')
    
