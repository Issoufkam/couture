from rest_framework import serializers, viewsets, permissions, status
from rest_framework.response import Response
from .models import NoteAtelier

class NoteAtelierSerializer(serializers.ModelSerializer):
    auteur_nom = serializers.CharField(source='auteur.username', read_only=True)
    atelier_nom = serializers.CharField(source='atelier.nom', read_only=True)

    class Meta:
        model = NoteAtelier
        fields = [
            'id', 'auteur', 'auteur_nom', 'atelier', 'atelier_nom', 
            'commande', 'note', 'commentaire', 'created_at'
        ]
        read_only_fields = ['id', 'auteur', 'created_at']

class NoteAtelierViewSet(viewsets.ModelViewSet):
    """
    Gestion des avis. 
    Les clients peuvent noter un atelier uniquement pour une commande TERMINE.
    """
    queryset = NoteAtelier.objects.filter(deleted_at__isnull=True)
    serializer_class = NoteAtelierSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        atelier_id = self.request.query_params.get('atelier')
        if atelier_id:
            return self.queryset.filter(atelier_id=atelier_id)
        return self.queryset

    def perform_create(self, serializer):
        commande = serializer.validated_data.get('commande')
        
        # Vérification : Commande terminée ?
        if commande.statut != 'TERMINE':
            raise serializers.ValidationError("Vous ne pouvez noter l'atelier qu'une fois la commande terminée.")
        
        # Vérification : C'est bien le client de la commande ?
        if commande.client != self.request.user:
            raise serializers.ValidationError("Vous ne pouvez noter qu'une commande qui vous appartient.")

        serializer.save(auteur=self.request.user, atelier=commande.atelier)
