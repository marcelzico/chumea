"""
Admin M08 — hérite de core.admin.BaseModelAdmin (soft delete, all_objects).
"""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from core.admin import BaseModelAdmin

from .models import (
    EvolutionAppareilInstance,
    EvolutionAppareilTemplate,
    EvolutionInstance,
    EvolutionSigneCocherInstance,
    EvolutionSigneCocherTemplate,
    EvolutionSigneCompleterInstance,
    EvolutionSigneCompleterTemplate,
    EvolutionTemplate,
    EvolutionTempsInstance,
    EvolutionTempsTemplate,
    GabaritAppareil,
    GabaritSigneCocher,
    GabaritSigneCompleter,
    GabaritTemplate,
    GabaritTemps,
    ObservationAppareilInstance,
    ObservationAppareilTemplate,
    ObservationInstance,
    ObservationSigneCocherInstance,
    ObservationSigneCocherTemplate,
    ObservationSigneCompleterInstance,
    ObservationSigneCompleterTemplate,
    ObservationTemplate,
    ObservationTempsInstance,
    ObservationTempsTemplate,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC OBSERVATION INITIALE                                 ║
# ╚════════════════════════════════════════════════════════════╝

class ObsSigneCocherTInline(admin.TabularInline):
    model = ObservationSigneCocherTemplate
    extra = 1
    fields = ("nom", "ordre", "description")


class ObsSigneCompleterTInline(admin.TabularInline):
    model = ObservationSigneCompleterTemplate
    extra = 1
    fields = ("nom", "type_valeur", "options", "unite", "valeur_min", "valeur_max", "ordre")


class ObsTempsTInline(admin.StackedInline):
    model = ObservationTempsTemplate
    extra = 0
    fields = ("nom", "ordre", "description")
    show_change_link = True


class ObsAppareilTInline(admin.StackedInline):
    model = ObservationAppareilTemplate
    extra = 0
    fields = ("appareil", "ordre", "description")
    show_change_link = True


@admin.register(ObservationTemplate)
class ObservationTemplateAdmin(BaseModelAdmin):
    list_display = ("nom", "service", "version", "est_actif", "est_par_defaut")
    list_filter = ("service", "est_actif")
    inlines = [ObsAppareilTInline]


@admin.register(ObservationAppareilTemplate)
class ObservationAppareilTemplateAdmin(BaseModelAdmin):
    list_display = ("appareil", "template", "ordre")
    inlines = [ObsTempsTInline]


@admin.register(ObservationTempsTemplate)
class ObservationTempsTemplateAdmin(BaseModelAdmin):
    list_display = ("nom", "appareil_template", "ordre")
    inlines = [ObsSigneCocherTInline, ObsSigneCompleterTInline]


@admin.register(ObservationInstance)
class ObservationInstanceAdmin(BaseModelAdmin):
    list_display = ("template", "patient", "admission", "date_heure", "statut")
    list_filter = ("statut", "template__service")
    readonly_fields = ("date_heure",)


# @admin.register(ObservationSigneCompleterInstance)
# class ObservationSigneCompleterInstanceAdmin(BaseModelAdmin):
#     list_display = ("signe_template", "valeur_affichee", "temps_instance")
#     readonly_fields = (
#         "temps_instance", "signe_template", "valeur_texte",
#         "valeur_nombre", "valeur_choix", "unite", "date_heure",
#     )

#     @admin.display(description="Valeur")
#     def valeur_affichee(self, obj):
#         return obj.valeur_affichee

admin.site.register(ObservationSigneCompleterInstance)

admin.site.register(
    [
        ObservationSigneCocherTemplate,
        ObservationSigneCompleterTemplate,
        ObservationAppareilInstance,
        ObservationTempsInstance,
        ObservationSigneCocherInstance,
    ],
    BaseModelAdmin,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC ÉVOLUTION                                            ║
# ╚════════════════════════════════════════════════════════════╝

class EvoSigneCocherTInline(admin.TabularInline):
    model = EvolutionSigneCocherTemplate
    extra = 1
    fields = ("nom", "ordre", "description")


class EvoSigneCompleterTInline(admin.TabularInline):
    model = EvolutionSigneCompleterTemplate
    extra = 1
    fields = ("nom", "type_valeur", "options", "unite", "valeur_min", "valeur_max", "ordre")


class EvoTempsTInline(admin.StackedInline):
    model = EvolutionTempsTemplate
    extra = 0
    fields = ("nom", "ordre", "description")
    show_change_link = True


class EvoAppareilTInline(admin.StackedInline):
    model = EvolutionAppareilTemplate
    extra = 0
    fields = ("appareil", "ordre", "description")
    show_change_link = True


@admin.register(EvolutionTemplate)
class EvolutionTemplateAdmin(BaseModelAdmin):
    list_display = ("nom", "patient", "hospitalisation", "version", "est_actif")
    list_filter = ("est_actif",)
    search_fields = ("patient__nom", "patient__prenom")
    inlines = [EvoAppareilTInline]


@admin.register(EvolutionAppareilTemplate)
class EvolutionAppareilTemplateAdmin(BaseModelAdmin):
    list_display = ("appareil", "template", "ordre")
    inlines = [EvoTempsTInline]


@admin.register(EvolutionTempsTemplate)
class EvolutionTempsTemplateAdmin(BaseModelAdmin):
    list_display = ("nom", "appareil_template", "ordre")
    inlines = [EvoSigneCocherTInline, EvoSigneCompleterTInline]


@admin.register(EvolutionInstance)
class EvolutionInstanceAdmin(BaseModelAdmin):
    list_display = ("template", "patient", "hospitalisation", "date_heure", "statut")
    list_filter = ("statut",)
    readonly_fields = ("date_heure",)


@admin.register(EvolutionSigneCompleterInstance)
class EvolutionSigneCompleterInstanceAdmin(BaseModelAdmin):
    list_display = ("signe_template", "valeur_affichee", "temps_instance")
    readonly_fields = (
        "temps_instance", "signe_template", "valeur_texte",
        "valeur_nombre", "valeur_choix", "unite", "date_heure",
    )

    @admin.display(description="Valeur")
    def valeur_affichee(self, obj):
        return obj.valeur_affichee


admin.site.register(
    [
        EvolutionSigneCocherTemplate,
        EvolutionSigneCompleterTemplate,
        EvolutionAppareilInstance,
        EvolutionTempsInstance,
        EvolutionSigneCocherInstance,
    ],
    BaseModelAdmin,
)


# ---------- Gabarits ----------

class GabaritSigneCocherInline(admin.TabularInline):
    model = GabaritSigneCocher
    extra = 1
    fields = ("nom", "ordre", "description")


class GabaritSigneCompleterInline(admin.TabularInline):
    model = GabaritSigneCompleter
    extra = 1
    fields = ("nom", "type_valeur", "options", "unite", "valeur_min", "valeur_max", "ordre")


class GabaritTempsInline(admin.StackedInline):
    model = GabaritTemps
    extra = 0
    fields = ("nom", "ordre", "description")
    show_change_link = True


class GabaritAppareilInline(admin.StackedInline):
    model = GabaritAppareil
    extra = 0
    fields = ("appareil", "ordre", "description")
    show_change_link = True


@admin.register(GabaritTemplate)
class GabaritTemplateAdmin(BaseModelAdmin):
    list_display = ("nom", "categorie", "est_actif", "nb_appareils", "actions_export")
    list_filter = ("categorie", "est_actif")
    search_fields = ("nom", "description")
    inlines = [GabaritAppareilInline]

    @admin.display(description="Appareils")
    def nb_appareils(self, obj):
        return obj.appareils.count()

    @admin.display(description="Export")
    def actions_export(self, obj):
        return format_html(
            '<a class="button" href="{}">JSON</a>',
            reverse("observations_web:export_gabarit_json", args=[obj.pk]),
        )


@admin.register(GabaritAppareil)
class GabaritAppareilAdmin(BaseModelAdmin):
    list_display = ("appareil", "gabarit", "ordre")
    list_filter = ("appareil", "gabarit__categorie")
    inlines = [GabaritTempsInline]


@admin.register(GabaritTemps)
class GabaritTempsAdmin(BaseModelAdmin):
    list_display = ("nom", "appareil", "ordre")
    list_filter = ("nom",)
    inlines = [GabaritSigneCocherInline, GabaritSigneCompleterInline]


admin.site.register([GabaritSigneCocher, GabaritSigneCompleter], BaseModelAdmin)

