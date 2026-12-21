"""
Filtres DRF pour l'app consultations.
"""
import django_filters

from .models import SuiviPostHospitalisation, Visite


class VisiteFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(
        field_name='patient__numero_patient', lookup_expr='icontains',
    )
    type_visite = django_filters.CharFilter()
    statut = django_filters.CharFilter()
    decision = django_filters.CharFilter()
    date_min = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_max = django_filters.DateFilter(field_name='date', lookup_expr='lte')

    class Meta:
        model = Visite
        fields = ['patient', 'type_visite', 'statut', 'decision']


class SuiviPostHospitalisationFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(
        field_name='patient__numero_patient', lookup_expr='icontains',
    )
    hospitalisation = django_filters.UUIDFilter()
    type_suivi = django_filters.CharFilter()
    statut = django_filters.CharFilter()
    date_min = django_filters.DateTimeFilter(field_name='date_heure', lookup_expr='gte')
    date_max = django_filters.DateTimeFilter(field_name='date_heure', lookup_expr='lte')

    class Meta:
        model = SuiviPostHospitalisation
        fields = ['patient', 'hospitalisation', 'type_suivi', 'statut']


