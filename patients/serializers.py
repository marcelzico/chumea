from rest_framework import serializers
from .models import Patient, PersonneContacter, DocumentPatient


class PatientSerializer(serializers.ModelSerializer):
    nom_complet = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    age_mois = serializers.IntegerField(read_only=True)

    class Meta:
        model = Patient
        fields = (
            'id', 'numero_patient', 'nom', 'prenom', 'genre', 'date_naissance',
            'lieu_naissance', 'adresse_exacte', 'commune', 'fokontany',
            'telephone', 'groupe_sanguin', 'nom_complet', 'age', 'age_mois',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'numero_patient', 'created_at', 'updated_at')

    def validate(self, data):
        commune = data.get('commune') or getattr(self.instance, 'commune', None)
        fokontany = data.get('fokontany') or getattr(self.instance, 'fokontany', None)
        if commune and fokontany and fokontany.commune_id != commune.id:
            raise serializers.ValidationError(
                "Le fokontany n'appartient pas à la commune sélectionnée."
            )
        return data


class PersonneContacterSerializer(serializers.ModelSerializer):
    class Meta:
        model = PersonneContacter
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_deleted', 'deleted_at')


class DocumentPatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentPatient
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_deleted', 'deleted_at')

