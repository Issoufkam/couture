from rest_framework import serializers
from .models import Categorie, ModeleCouture

class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = ['id', 'nom', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

class ModeleCoutureSerializer(serializers.ModelSerializer):
    nom_categorie = serializers.CharField(source='categorie.nom', read_only=True)
    nom_atelier = serializers.CharField(source='atelier.nom', read_only=True)

    class Meta:
        model = ModeleCouture
        fields = [
            'id', 'atelier', 'nom_atelier', 'categorie', 'nom_categorie',
            'nom', 'description', 'image', 'prix_indicatif', 
            'temps_confection_estime', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
