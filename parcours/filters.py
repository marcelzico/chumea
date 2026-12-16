"""
Filtres DRF pour l'app parcours.
Utilise django-filter pour des filtres expressifs (patient, statut, service, dates).
"""
import django_filters

from .models import (
    Admission, Deces, EpisodeATU, Hospitalisation,
    Lit, MouvementPatient, Sortie, Unite,
)


class EpisodeATUFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter(field_name='visite__patient__pk')
    patient_numero = django_filters.CharFilter(field_name='visite__patient__numero_patient', lookup_expr='icontains')
    statut = django_filters.ChoiceFilter(choices=[(c[0], c[0]) for c in __import__('parcours.constants', fromlist=['STATUT_EPISODE_CHOICES']).STATUT_EPISODE_CHOICES])
    triage = django_filters.CharFilter()
    date_arrivee_min = django_filters.DateTimeFilter(field_name='date_heure_arrivee', lookup_expr='gte')
    date_arrivee_max = django_filters.DateTimeFilter(field_name='date_heure_arrivee', lookup_expr='lte')
    patient_anonyme = django_filters.BooleanFilter()
    decision = django_filters.CharFilter()

    class Meta:
        model = EpisodeATU
        fields = ['patient', 'patient_numero', 'statut', 'triage', 'patient_anonyme', 'decision']


class AdmissionFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(field_name='patient__numero_patient', lookup_expr='icontains')
    statut = django_filters.CharFilter()
    type_admission = django_filters.CharFilter()
    service = django_filters.UUIDFilter()
    service_code = django_filters.CharFilter(field_name='service__code')
    date_admission_min = django_filters.DateTimeFilter(field_name='date_heure_admission', lookup_expr='gte')
    date_admission_max = django_filters.DateTimeFilter(field_name='date_heure_admission', lookup_expr='lte')

    class Meta:
        model = Admission
        fields = ['patient', 'statut', 'type_admission', 'service']


class HospitalisationFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(field_name='patient__numero_patient', lookup_expr='icontains')
    service = django_filters.UUIDFilter()
    service_code = django_filters.CharFilter(field_name='service__code')
    active = django_filters.BooleanFilter(method='filter_active')

    def filter_active(self, queryset, name, value):
        if value is True:
            return queryset.filter(date_heure_sortie__isnull=True)
        if value is False:
            return queryset.filter(date_heure_sortie__isnull=False)
        return queryset

    class Meta:
        model = Hospitalisation
        fields = ['patient', 'service', 'active']


class LitFilter(django_filters.FilterSet):
    service = django_filters.UUIDFilter()
    service_code = django_filters.CharFilter(field_name='service__code')
    statut = django_filters.UUIDFilter()
    statut_code = django_filters.CharFilter(field_name='statut__code')
    occupe = django_filters.BooleanFilter(method='filter_occupe')

    def filter_occupe(self, queryset, name, value):
        if value is True:
            return queryset.filter(hospitalisations__date_heure_sortie__isnull=True).distinct()
        if value is False:
            return queryset.exclude(hospitalisations__date_heure_sortie__isnull=True)
        return queryset

    class Meta:
        model = Lit
        fields = ['service', 'statut']


class MouvementPatientFilter(django_filters.FilterSet):
    hospitalisation = django_filters.UUIDFilter()
    type_mouvement = django_filters.CharFilter()
    active = django_filters.BooleanFilter(method='filter_active')

    def filter_active(self, queryset, name, value):
        if value is True:
            return queryset.filter(hospitalisation__date_heure_sortie__isnull=True)
        return queryset

    class Meta:
        model = MouvementPatient
        fields = ['hospitalisation', 'type_mouvement']


class SortieFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(field_name='patient__numero_patient', lookup_expr='icontains')
    type_sortie = django_filters.CharFilter()
    date_min = django_filters.DateTimeFilter(field_name='date_heure', lookup_expr='gte')
    date_max = django_filters.DateTimeFilter(field_name='date_heure', lookup_expr='lte')

    class Meta:
        model = Sortie
        fields = ['patient', 'type_sortie']


class DecesFilter(django_filters.FilterSet):
    patient = django_filters.UUIDFilter()
    patient_numero = django_filters.CharFilter(field_name='patient__numero_patient', lookup_expr='icontains')
    type_cause = django_filters.CharFilter()
    certificat_etabli = django_filters.BooleanFilter()
    date_min = django_filters.DateTimeFilter(field_name='date_heure_deces', lookup_expr='gte')
    date_max = django_filters.DateTimeFilter(field_name='date_heure_deces', lookup_expr='lte')

    class Meta:
        model = Deces
        fields = ['patient', 'type_cause', 'certificat_etabli']


class UniteFilter(django_filters.FilterSet):
    service = django_filters.UUIDFilter()
    service_code = django_filters.CharFilter(field_name='service__code')

    class Meta:
        model = Unite
        fields = ['service']
        