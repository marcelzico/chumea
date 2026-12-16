from django.contrib import admin

from core.admin import BaseModelAdmin
from .models import Patient, PersonneContacter, DocumentPatient


class PersonneContacterInline(admin.TabularInline):
    model = PersonneContacter
    extra = 0
    fields = ('nom', 'prenom', 'relation', 'qualite', 'telephone', 'principal')


class DocumentPatientInline(admin.TabularInline):
    model = DocumentPatient
    extra = 0
    fields = ('titre', 'contexte', 'statut', 'fichier')


@admin.register(Patient)
class PatientAdmin(BaseModelAdmin):
    list_display = ('numero_patient', 'nom', 'prenom', 'genre', 'date_naissance', 'age', 'telephone', 'is_deleted')
    list_filter = ('genre', 'groupe_sanguin', 'commune')
    search_fields = ('numero_patient', 'nom', 'prenom', 'telephone')
    readonly_fields = ('age', 'age_mois')
    autocomplete_fields = ('commune', 'fokontany')
    inlines = [PersonneContacterInline, DocumentPatientInline]

    fieldsets = (
        ('Identification', {
            'fields': ('numero_patient', 'nom', 'prenom', 'genre', 'date_naissance', 'lieu_naissance')
        }),
        ('Localisation', {'fields': ('adresse_exacte', 'commune', 'fokontany')}),
        ('Contact & médical', {'fields': ('telephone', 'groupe_sanguin')}),
        ('Âge calculé', {'fields': ('age', 'age_mois')}),
    )

    def age(self, obj):
        return obj.age if obj else '-'
    age.short_description = 'Âge (années)'

    def age_mois(self, obj):
        return obj.age_mois if obj else '-'
    age_mois.short_description = 'Âge (mois)'


@admin.register(PersonneContacter)
class PersonneContacterAdmin(BaseModelAdmin):
    list_display = ('nom', 'relation', 'patient', 'telephone', 'principal', 'is_deleted')
    list_filter = ('relation', 'principal')
    search_fields = ('nom', 'prenom', 'telephone')
    autocomplete_fields = ('patient',)


@admin.register(DocumentPatient)
class DocumentPatientAdmin(BaseModelAdmin):
    list_display = ('titre', 'patient', 'contexte', 'statut', 'is_deleted')
    list_filter = ('contexte', 'statut')
    search_fields = ('titre', 'patient__numero_patient')
    autocomplete_fields = ('patient',)
    

