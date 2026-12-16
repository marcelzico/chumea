from rest_framework import serializers
from .models import (
    AntecedentMedical, AntecedentChirurgical,
    AntecedentFamilial, MaladieChronique, Allergie,
)

_READONLY = ('id', 'created_at', 'updated_at', 'is_deleted', 'deleted_at', 'cree_par')


class _BaseSerializer(serializers.ModelSerializer):
    cree_par_nom = serializers.SerializerMethodField(read_only=True)

    class Meta:
        read_only_fields = _READONLY

    def get_cree_par_nom(self, obj):
        if not obj.cree_par:
            return None
        return f"{obj.cree_par.prenom} {obj.cree_par.nom}".strip() or obj.cree_par.email

class AntecedentMedicalSerializer(_BaseSerializer):
    class Meta(_BaseSerializer.Meta):
        model = AntecedentMedical
        fields = '__all__'


class AntecedentChirurgicalSerializer(_BaseSerializer):
    class Meta(_BaseSerializer.Meta):
        model = AntecedentChirurgical
        fields = '__all__'


class AntecedentFamilialSerializer(_BaseSerializer):
    class Meta(_BaseSerializer.Meta):
        model = AntecedentFamilial
        fields = '__all__'


class MaladieChroniqueSerializer(_BaseSerializer):
    class Meta(_BaseSerializer.Meta):
        model = MaladieChronique
        fields = '__all__'


class AllergieSerializer(_BaseSerializer):
    class Meta(_BaseSerializer.Meta):
        model = Allergie
        fields = '__all__'
        
