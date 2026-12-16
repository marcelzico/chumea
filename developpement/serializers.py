from rest_framework import serializers

from .models import (
    DeveloppementPsychomoteur, DeveloppementStaturoPonderal,
    TannerGarcon, TannerFille,
)


class DeveloppementPsychomoteurSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)

    class Meta:
        model = DeveloppementPsychomoteur
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_deleted', 'deleted_at')


class DeveloppementStaturoPonderalSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)

    class Meta:
        model = DeveloppementStaturoPonderal
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_deleted', 'deleted_at',
                            'z_poids_age', 'z_taille_age', 'z_bmi_age', 'z_poids_taille', 'imc')


class TannerGarconSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)

    class Meta:
        model = TannerGarcon
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_deleted', 'deleted_at')


class TannerFilleSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)

    class Meta:
        model = TannerFille
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_deleted', 'deleted_at')
    
