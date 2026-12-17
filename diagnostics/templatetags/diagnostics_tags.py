"""
Template tags M11 — diagnostics.
Permet de charger les données diagnostics à la volée dans la fiche patient
(sans modifier PatientDetailView).
"""
from django import template

from ..models import DiagnosticAdmission, DiagnosticConsultation

register = template.Library()


@register.inclusion_tag(
    'patients/partials_patient/_onglet_diagnostics.html',
    takes_context=True,
)
def onglet_diagnostics(context, patient, limite=5):
    """
    Aperçu des diagnostics d'un patient — utilisé dans l'onglet « Diagnostics »
    de la fiche patient.
    """
    return {
        'patient': patient,
        'user': context.get('user'),
        'diagnostics_consultation': DiagnosticConsultation.objects.filter(
            patient=patient
        ).select_related('visite').order_by('-date_diagnostic')[:limite],
        'diagnostics_admission': DiagnosticAdmission.objects.filter(
            patient=patient
        ).select_related('admission').order_by('-date_diagnostic')[:limite],
        'nb_consultation': DiagnosticConsultation.objects.filter(patient=patient).count(),
        'nb_admission': DiagnosticAdmission.objects.filter(patient=patient).count(),
    }

