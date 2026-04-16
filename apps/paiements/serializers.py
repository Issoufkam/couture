from rest_framework import serializers
from .models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    nom_client = serializers.CharField(source='commande.client.username', read_only=True)

    class Meta:
        model = Transaction
        fields = [
            'id', 'commande', 'nom_client', 'montant', 'mode_paiement',
            'statut', 'reference_externe', 'created_at', 'updated_at', 'deleted_at'
        ]
        # Les données comptables ne doivent pas être modifiables après création
        read_only_fields = ['id', 'montant', 'reference_externe', 'created_at', 'updated_at']
