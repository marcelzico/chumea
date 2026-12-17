"""
Template tags M11 — actes.
Permet de charger les données actes à la volée dans la fiche patient.
"""
from django import template

from ..models import (
    PrescriptionExamenAdmission, PrescriptionExamenConsultation,
    PrescriptionTraitement,
)

register = template.Library()


@register.inclusion_tag(
    'patients/partials_patient/_onglet_actes.html',
    takes_context=True,
)
def onglet_actes(context, patient, limite=5):
    """
    Aperçu des actes d'un patient — utilisé dans l'onglet « Actes »
    de la fiche patient.
    """
    return {
        'patient': patient,
        'user': context.get('user'),
        'prescriptions_examens_consultation': PrescriptionExamenConsultation.objects.filter(
            patient=patient
        ).order_by('-date_heure_prescription')[:limite],
        'prescriptions_examens_admission': PrescriptionExamenAdmission.objects.filter(
            patient=patient
        ).order_by('-date_heure_prescription')[:limite],
        'prescriptions_traitement': PrescriptionTraitement.objects.filter(
            patient=patient
        ).order_by('-date_heure')[:limite],
        'nb_examens_consultation': PrescriptionExamenConsultation.objects.filter(patient=patient).count(),
        'nb_examens_admission': PrescriptionExamenAdmission.objects.filter(patient=patient).count(),
        'nb_traitements': PrescriptionTraitement.objects.filter(patient=patient).count(),
    }

