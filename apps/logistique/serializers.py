from rest_framework import serializers
from .models import Livraison
from apps.confections.serializers import CommandeSerializer

class LivraisonSerializer(serializers.ModelSerializer):
    # On inclut des détails de la commande pour le livreur (adresse, nom client...)
    commande_details = CommandeSerializer(source='commande', read_only=True)
    nom_livreur = serializers.CharField(source='livreur.username', read_only=True)
    telephone_livreur = serializers.CharField(source='livreur.telephone', read_only=True)

    class Meta:
        model = Livraison
        fields = [
            'id', 'commande', 'commande_details', 'livreur', 'nom_livreur',
            'telephone_livreur', 'statut', 'frais_livraison', 'date_recuperation',
            'date_livraison_effective', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
