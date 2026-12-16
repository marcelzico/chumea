"""
Décoration dynamique de PatientAdmin — injection des inlines M05.
"""
from django.contrib import admin

try:
    from patients.models import Patient
    from patients.admin import PatientAdmin
except ImportError:  # pragma: no cover
    Patient = None
    PatientAdmin = None


def _inject_inlines():
    if Patient is None or PatientAdmin is None:
        return
    if getattr(PatientAdmin, '_antecedents_injected', False):
        return

    from django.contrib.admin import TabularInline
    from .models import (
        AntecedentMedical, AntecedentChirurgical,
        AntecedentFamilial, MaladieChronique, Allergie,
    )

    class _BaseInline(TabularInline):
        extra = 0
        show_change_link = True
        classes = ('collapse',)

    class AntecedentMedicalInline(_BaseInline):
        model = AntecedentMedical
        fields = ('contexte', 'date_periode', 'date_approximatif', 'duree', 'traitement_recu')

    class AntecedentChirurgicalInline(_BaseInline):
        model = AntecedentChirurgical
        fields = ('contexte', 'indication', 'date_periode', 'date_approximatif', 'duree', 'complications')
    
    class AntecedentFamilialInline(_BaseInline):
        model = AntecedentFamilial
        fields = (
            'rang_fratrie',
            'etat_sante_ascendant_maternel',
            'etat_sante_ascendant_paternel',
            'tares_familiales',
        )

    class MaladieChroniqueInline(_BaseInline):
        model = MaladieChronique
        fields = ('pathologie', 'connu_depuis', 'traitement')

    class AllergieInline(_BaseInline):
        model = Allergie
        fields = ('allergene', 'classification', 'gravite', 'statut')

    PatientAdmin.inlines = list(PatientAdmin.inlines) + [
        AntecedentMedicalInline,
        AntecedentChirurgicalInline,
        AntecedentFamilialInline,
        MaladieChroniqueInline,
        AllergieInline,
    ]
    PatientAdmin._antecedents_injected = True

    try:
        admin.site.unregister(Patient)
    except admin.sites.NotRegistered:
        pass
    admin.site.register(Patient, PatientAdmin)


_inject_inlines()

