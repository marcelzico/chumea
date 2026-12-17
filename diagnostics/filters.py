"""
Filtres DRF pour l'app diagnostics.
"""
import django_filters

from .models import DiagnosticAdmission, DiagnosticConsultation


class DiagnosticConsultationFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(
        field_name='patient__numero_patient', lookup_expr='icontains',
    )
    visite = django_filters.UUIDFilter()
    episode_atu = django_filters.UUIDFilter()
    type = django_filters.CharFilter()
    statut = django_filters.CharFilter()
    code_cim = django_filters.CharFilter(lookup_expr='icontains')
    date_min = django_filters.DateTimeFilter(field_name='date_diagnostic', lookup_expr='gte')
    date_max = django_filters.DateTimeFilter(field_name='date_diagnostic', lookup_expr='lte')

    class Meta:
        model = DiagnosticConsultation
        fields = ['patient', 'visite', 'episode_atu', 'type', 'statut', 'code_cim']


class DiagnosticAdmissionFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(
        field_name='patient__numero_patient', lookup_expr='icontains',
    )
    admission = django_filters.UUIDFilter()
    hospitalisation = django_filters.UUIDFilter()
    type = django_filters.CharFilter()
    statut = django_filters.CharFilter()
    code_cim = django_filters.CharFilter(lookup_expr='icontains')
    version = django_filters.NumberFilter()
    date_min = django_filters.DateTimeFilter(field_name='date_diagnostic', lookup_expr='gte')
    date_max = django_filters.DateTimeFilter(field_name='date_diagnostic', lookup_expr='lte')

    class Meta:
        model = DiagnosticAdmission
        fields = ['patient', 'admission', 'hospitalisation', 'type', 'statut', 'code_cim', 'version']

