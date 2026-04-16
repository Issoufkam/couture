from django.db import models
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Livraison
from .serializers import LivraisonSerializer
from apps.users.permissions import IsLivreur

class LivraisonViewSet(viewsets.ModelViewSet):
    """
    Gestion des livraisons. 
    Les livreurs peuvent accepter des courses en attente.
    """
    queryset = Livraison.objects.filter(deleted_at__isnull=True).order_by('-created_at')
    serializer_class = LivraisonSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'CLIENT':
            return self.queryset.filter(commande__client=user)
        elif user.role == 'LIVREUR':
            # Un livreur voit les courses disponibles OU celles qu'il a déjà acceptées
            return self.queryset.filter(models.Q(statut='EN_ATTENTE_LIVREUR') | models.Q(livreur=user))
        elif user.role == 'TAILLEUR':
            return self.queryset.filter(commande__atelier__chef_atelier=user)
        return self.queryset

    @action(detail=True, methods=['post'], permission_classes=[IsLivreur])
    def accepter_livraison(self, request, pk=None):
        """Logique 'Premier arrivé, Premier servi' pour l'assignation automatique."""
        livraison = self.get_object()
        
        if livraison.statut != 'EN_ATTENTE_LIVREUR':
            return Response(
                {"detail": "Cette livraison a déjà été acceptée par un autre livreur ou n'est plus disponible."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Assignation du livreur et passage au statut ACCEPTE
        livraison.livreur = request.user
        livraison.statut = 'ACCEPTE'
        livraison.save()

        # Notifications
        from apps.utils.notifications import NotificationService
        NotificationService.send_to_user(
            livraison.commande.atelier.chef_atelier,
            "Course acceptée",
            f"Le livreur {request.user.username} a accepté la livraison de la commande {livraison.commande.modele_nom}."
        )
        NotificationService.send_to_user(
            livraison.commande.client,
            "Livreur assigné",
            f"Votre colis a été pris en charge par {request.user.username}."
        )
        
        return Response(LivraisonSerializer(livraison).data)

    @action(detail=True, methods=['post'], permission_classes=[IsLivreur])
    def confirmer_recuperation(self, request, pk=None):
        """Le livreur confirme qu'il a récupéré le colis à l'atelier."""
        livraison = self.get_object()
        if livraison.livreur != request.user:
            return Response({"detail": "Vous n'êtes pas assigné à cette livraison."}, status=status.HTTP_403_FORBIDDEN)
            
        livraison.statut = 'EN_ROUTE'
        livraison.date_recuperation = timezone.now()
        livraison.save()
        
        # On peut aussi mettre à jour le statut de la commande si besoin
        livraison.commande.statut = 'LIVRAISON'
        livraison.commande.save()

        # Notification Client
        from apps.utils.notifications import NotificationService
        NotificationService.send_to_user(
            livraison.commande.client,
            "Colis en route",
            f"Le livreur a récupéré votre commande '{livraison.commande.modele_nom}' et arrive vers vous."
        )
        
        return Response(LivraisonSerializer(livraison).data)

    @action(detail=True, methods=['post'], permission_classes=[IsLivreur])
    def confirmer_livraison(self, request, pk=None):
        """Le livreur confirme que le client a reçu le colis."""
        livraison = self.get_object()
        if livraison.livreur != request.user:
            return Response({"detail": "Vous n'êtes pas assigné à cette livraison."}, status=status.HTTP_403_FORBIDDEN)
            
        livraison.statut = 'LIVRE'
        livraison.date_livraison_effective = timezone.now()
        livraison.save()
        
        # Commande terminée
        livraison.commande.statut = 'TERMINE'
        livraison.commande.save()

        # Notifications
        from apps.utils.notifications import NotificationService
        NotificationService.send_to_user(
            livraison.commande.client,
            "Commande livrée",
            f"Merci d'avoir utilisé Mon Couturier ! Votre commande {livraison.commande.modele_nom} est livrée."
        )
        NotificationService.send_to_user(
            livraison.commande.atelier.chef_atelier,
            "Livraison terminée",
            f"La commande {livraison.commande.modele_nom} a été livrée avec succès par {request.user.username}."
        )
        
        return Response(LivraisonSerializer(livraison).data)
