from rest_framework import serializers
from .models import DroitAcces


class DroitAccesSerializer(serializers.ModelSerializer):
    class Meta:
        model = DroitAcces
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_deleted', 'deleted_at')
        
