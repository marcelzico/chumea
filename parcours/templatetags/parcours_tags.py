"""
Template tags M10 — parcours.
Permet de charger les données parcours à la volée dans un template (ex. onglet
de la fiche patient) sans modifier la vue PatientDetailView du socle.
"""
from django import template

from ..models import Admission, EpisodeATU, Hospitalisation, Sortie, Deces

register = template.Library()


@register.inclusion_tag(
    'patients/partials_patient/_onglet_parcours.html',
    takes_context=True,
)
def onglet_parcours(context, patient, limite=5):
    """
    Aperçu du parcours d'un patient — utilisé dans l'onglet « Parcours » de
    la fiche patient.

    Paramètres :
    - patient : instance Patient
    - limite : nombre max d'items par catégorie (défaut 5)
    """
    return {
        'patient': patient,
        'user': context.get('user'),
        'episodes': EpisodeATU.objects.filter(
            visite__patient=patient
        ).order_by('-date_heure_arrivee')[:limite],
        'admissions_actives': Admission.objects.filter(
            patient=patient, statut__in=['brouillon', 'en_attente']
        ).order_by('-date_heure_admission')[:limite],
        'hospitalisations_actives': Hospitalisation.objects.filter(
            patient=patient, date_heure_sortie__isnull=True
        ).order_by('-date_heure_entree')[:limite],
        'nb_episodes': EpisodeATU.objects.filter(visite__patient=patient).count(),
        'nb_admissions': Admission.objects.filter(patient=patient).count(),
        'nb_hospitalisations': Hospitalisation.objects.filter(patient=patient).count(),
        'nb_sorties': Sortie.objects.filter(patient=patient).count(),
        'nb_deces': Deces.objects.filter(patient=patient).count(),
    }


@register.simple_tag
def url_parcours_patient(nom, patient, *args):
    """
    Raccourci pour générer une URL parcours_patient_web:* scopée patient.
    Usage : {% url_parcours_patient 'atu_create' patient %}
    """
    from django.urls import reverse
    return reverse(f'parcours_patient_web:{nom}', args=[patient.pk, *args])


