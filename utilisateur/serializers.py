from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Utilisateur, Profil


class ProfilSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profil
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_deleted', 'deleted_at')


class UtilisateurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Utilisateur
        fields = (
            'id', 'email', 'nom', 'prenom', 'telephone', 'profil', 'profil_code',
            'specialite', 'is_active', 'is_staff', 'date_joined',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'date_joined', 'created_at', 'updated_at')


class UtilisateurCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = Utilisateur
        fields = ('email', 'nom', 'prenom', 'telephone', 'profil_code', 'specialite', 'password')

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = Utilisateur(**validated_data)
        user.set_password(password)
        user.save()
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['email'] = user.email
        token['nom_complet'] = user.nom_complet
        token['profil_code'] = user.profil_code
        return token


