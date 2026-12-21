"""
Template tags M12 — consultations.
Permet de charger les données consultations à la volée dans la fiche patient.
"""
from django import template

from ..models import SuiviPostHospitalisation, Visite

register = template.Library()


@register.inclusion_tag(
    'patients/partials_patient/_onglet_consultations.html',
    takes_context=True,
)
def onglet_consultations(context, patient, limite=5):
    return {
        'patient': patient,
        'user': context.get('user'),
        'visites': Visite.objects.filter(patient=patient).order_by('-date', '-heure_debut')[:limite],
        'visites_en_cours': Visite.objects.filter(patient=patient, statut='en_cours').count(),
        'nb_visites': Visite.objects.filter(patient=patient).count(),
        'suivis': SuiviPostHospitalisation.objects.filter(patient=patient).order_by('-date_heure')[:limite],
        'nb_suivis': SuiviPostHospitalisation.objects.filter(patient=patient).count(),
    }



