from rest_framework import serializers

from .models import Allaitement, Alimentation, VaccinationPev, VaccinationHorsPev


class AllaitementSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)

    class Meta:
        model = Allaitement
        fields = (
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'type_allaitement', 'age_allaitement_maternel_exclusif',
            'frequence_allaitement', 'age_diversification',
            'aliment_diversification', 'age_sevrage', 'remarque',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class AlimentationSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)

    class Meta:
        model = Alimentation
        fields = (
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'type_alimentation', 'aliments', 'description',
            'frequence', 'appetit', 'conclusion',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class VaccinationPevSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)

    class Meta:
        model = VaccinationPev
        fields = (
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'carnet_ref', 'multiple_lieu', 'lieu',
            'bcg', 'date_bcg', 'vpo_0', 'date_vpo_0',
            'sem_6', 'date_sem_6', 'sem_10', 'date_sem_10',
            'sem_14', 'date_sem_14',
            'mois_9', 'date_mois_9', 'mois_15', 'date_mois_15',
            'remarque', 'conclusion',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class VaccinationHorsPevSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)

    class Meta:
        model = VaccinationHorsPev
        fields = (
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'reference', 'lieu', 'date', 'vaccin',
            'dose_recu', 'dose_total_prevu',
            'indication', 'remarque', 'cree_par',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    