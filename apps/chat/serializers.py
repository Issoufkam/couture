from rest_framework import serializers
from .models import MessageChat

class MessageChatSerializer(serializers.ModelSerializer):
    expediteur_nom = serializers.CharField(source='expediteur.username', read_only=True)
    expediteur_role = serializers.CharField(source='expediteur.role', read_only=True)

    class Meta:
        model = MessageChat
        fields = [
            'id', 'commande', 'expediteur', 'expediteur_nom', 'expediteur_role',
            'texte', 'image', 'is_read', 'created_at'
        ]
        read_only_fields = ['id', 'expediteur', 'created_at']
