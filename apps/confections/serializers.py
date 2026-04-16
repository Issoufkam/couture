from rest_framework import serializers
from .models import Commande, EtapeProduction, PhotoTissu


class EtapeProductionSerializer(serializers.ModelSerializer):
    class Meta:
        model = EtapeProduction
        fields = ['id', 'nom_etape', 'statut', 'date_debut', 'date_fin',
                  'employe_responsable', 'updated_at', 'deleted_at']


class PhotoTissuSerializer(serializers.ModelSerializer):
    class Meta:
        model = PhotoTissu
        fields = ['id', 'commande', 'image', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CommandeSerializer(serializers.ModelSerializer):
    etapes = EtapeProductionSerializer(source='etapes_production', many=True, read_only=True)
    photos_tissus = PhotoTissuSerializer(many=True, read_only=True)
    nom_client = serializers.CharField(source='client.username', read_only=True)
    telephone_client = serializers.CharField(source='client.telephone', read_only=True)

    class Meta:
        model = Commande
        fields = [
            'id', 'client', 'nom_client', 'telephone_client', 'atelier', 'modele_nom',
            'mesures_details', 'prix_total', 'avance_payee', 'statut', 'etapes',
            'photos_tissus', 'date_commande', 'date_livraison_prevue',
            'photo_reference', 'deleted_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'deleted_at']