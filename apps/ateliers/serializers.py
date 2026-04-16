from rest_framework import serializers
from .models import Atelier, Affectation


class AffectationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Affectation
        fields = '__all__'


class AtelierSerializer(serializers.ModelSerializer):
    affectations = AffectationSerializer(many=True, read_only=True)

    class Meta:
        model = Atelier
        fields = [
            'id', 'nom', 'description', 'chef_atelier', 'commune',
            'latitude', 'longitude', 'telephone_atelier', 'created_at',
            'updated_at', 'affectations'
        ]
