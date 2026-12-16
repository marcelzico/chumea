from django.contrib import admin

from core.admin import BaseModelAdmin
from .models import (
    DeveloppementPsychomoteur, DeveloppementLangage, DeveloppementMotricite,
    DeveloppementPrehension, DeveloppementRelationnel,
    DeveloppementStaturoPonderal,
    TannerGarcon, TannerGarconPoilsPubiens, TannerGarconGenital,
    TannerFille, TannerFillePoilsPubiens, TannerFilleSeins, TannerFilleMenarche,
)


class LangageInline(admin.StackedInline):
    model = DeveloppementLangage
    extra = 0
    can_delete = False


class MotriciteInline(admin.StackedInline):
    model = DeveloppementMotricite
    extra = 0
    can_delete = False


class PrehensionInline(admin.StackedInline):
    model = DeveloppementPrehension
    extra = 0
    can_delete = False


class RelationnelInline(admin.StackedInline):
    model = DeveloppementRelationnel
    extra = 0
    can_delete = False


@admin.register(DeveloppementPsychomoteur)
class DeveloppementPsychomoteurAdmin(BaseModelAdmin):
    list_display = ('patient', 'date_evaluation', 'conclusion', 'is_deleted')
    list_filter = ('conclusion',)
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom')
    autocomplete_fields = ('patient',)
    readonly_fields = ('created_at', 'updated_at', 'deleted_at')
    inlines = [LangageInline, MotriciteInline, PrehensionInline, RelationnelInline]


@admin.register(DeveloppementStaturoPonderal)
class DeveloppementStaturoPonderalAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'date_mesure', 'poids', 'taille', 'imc',
        'z_poids_age', 'z_taille_age', 'is_deleted',
    )
    list_filter = ()
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom')
    autocomplete_fields = ('patient',)
    readonly_fields = ('z_poids_age', 'z_taille_age', 'z_bmi_age', 'z_poids_taille', 'imc',
                       'created_at', 'updated_at', 'deleted_at')


class TannerGarconPoilsInline(admin.StackedInline):
    model = TannerGarconPoilsPubiens
    extra = 0
    can_delete = False


class TannerGarconGenitalInline(admin.StackedInline):
    model = TannerGarconGenital
    extra = 0
    can_delete = False


@admin.register(TannerGarcon)
class TannerGarconAdmin(BaseModelAdmin):
    list_display = ('patient', 'date_evaluation', 'is_deleted')
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom')
    autocomplete_fields = ('patient',)
    readonly_fields = ('created_at', 'updated_at', 'deleted_at')
    inlines = [TannerGarconPoilsInline, TannerGarconGenitalInline]


class TannerFillePoilsInline(admin.StackedInline):
    model = TannerFillePoilsPubiens
    extra = 0
    can_delete = False


class TannerFilleSeinsInline(admin.StackedInline):
    model = TannerFilleSeins
    extra = 0
    can_delete = False


class TannerFilleMenarcheInline(admin.StackedInline):
    model = TannerFilleMenarche
    extra = 0
    can_delete = False


@admin.register(TannerFille)
class TannerFilleAdmin(BaseModelAdmin):
    list_display = ('patient', 'date_evaluation', 'is_deleted')
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom')
    autocomplete_fields = ('patient',)
    readonly_fields = ('created_at', 'updated_at', 'deleted_at')
    inlines = [TannerFillePoilsInline, TannerFilleSeinsInline, TannerFilleMenarcheInline]
    

