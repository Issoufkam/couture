from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import MessageChat
from .serializers import MessageChatSerializer
from apps.utils.notifications import NotificationService

class MessageChatViewSet(viewsets.ModelViewSet):
    """
    Messagerie entre Client et Artisan liée à une commande.
    """
    queryset = MessageChat.objects.filter(deleted_at__isnull=True).order_by('created_at')
    serializer_class = MessageChatSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        commande_id = self.request.query_params.get('commande')
        # On ne peut voir que les messages d'une commande à laquelle on a accès
        user = self.request.user
        
        qs = self.queryset
        if user.role == 'CLIENT':
            qs = qs.filter(commande__client=user)
        elif user.role == 'TAILLEUR':
            qs = qs.filter(commande__atelier__chef_atelier=user)
            
        if commande_id:
            qs = qs.filter(commande_id=commande_id)
        return qs

    def perform_create(self, serializer):
        commande = serializer.validated_data.get('commande')
        
        # Vérification d'accès à la commande
        user = self.request.user
        if user.role == 'CLIENT' and commande.client != user:
            raise permissions.exceptions.PermissionDenied("Vous n'avez pas accès à cette commande.")
        if user.role == 'TAILLEUR' and commande.atelier.chef_atelier != user:
            raise permissions.exceptions.PermissionDenied("Cet atelier ne vous appartient pas.")

        message = serializer.save(expediteur=user)
        
        # --- Notification Push ---
        # Déterminer le destinataire (si Client envoie -> Atelier Chef, si Atelier envoie -> Client)
        destinataire = None
        if user.role == 'CLIENT':
            destinataire = commande.atelier.chef_atelier
        elif user.role == 'TAILLEUR':
            destinataire = commande.client
            
        if destinataire:
            NotificationService.send_to_user(
                destinataire,
                f"Nouveau message de {user.username}",
                message.texte[:50] + "..." if len(message.texte) > 50 else message.texte,
                {"commande_id": str(commande.id), "type": "chat"}
            )
