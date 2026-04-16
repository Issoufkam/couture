from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Commande
from .serializers import CommandeSerializer
from .state_machine import peut_transitionner, TRANSITIONS_AUTORISEES

from apps.users.permissions import IsOwnerOrAtelier


class CommandeViewSet(viewsets.ModelViewSet):
    queryset = Commande.objects.filter(deleted_at__isnull=True).order_by('-date_commande')
    serializer_class = CommandeSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAtelier]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'CLIENT':
            return Commande.objects.filter(client=user, deleted_at__isnull=True)
        elif user.role == 'TAILLEUR':
            return Commande.objects.filter(atelier__chef_atelier=user, deleted_at__isnull=True)
        elif user.role == 'EMPLOYE':
            return Commande.objects.filter(
                atelier__affectations__employe=user, deleted_at__isnull=True
            ).distinct()
        return Commande.objects.filter(deleted_at__isnull=True).order_by('-date_commande')

    # B — State Machine: transition de statut contrôlée
    @action(detail=True, methods=['patch'], permission_classes=[permissions.IsAuthenticated])
    def changer_statut(self, request, pk=None):
        """
        Endpoint pour faire avancer le statut d'une commande de façon stricte.
        Exemple: PATCH /api/confections/commandes/{id}/changer_statut/
        Body: {"nouveau_statut": "COUPE"}
        """
        commande = self.get_object()
        nouveau_statut = request.data.get('nouveau_statut')

        if not nouveau_statut:
            return Response({"detail": "Le champ 'nouveau_statut' est requis."}, status=status.HTTP_400_BAD_REQUEST)

        if not peut_transitionner(commande.statut, nouveau_statut):
            transitions_ok = TRANSITIONS_AUTORISEES.get(commande.statut, [])
            return Response(
                {"detail": f"Transition interdite : '{commande.statut}' → '{nouveau_statut}'.",
                 "transitions_autorisees": transitions_ok},
                status=status.HTTP_400_BAD_REQUEST
            )

        commande.statut = nouveau_statut
        commande.save(update_fields=['statut', 'updated_at'])

        # Notifications Push
        from apps.utils.notifications import NotificationService
        NotificationService.send_to_user(
            commande.client, 
            "Mise à jour de votre commande",
            f"Votre commande '{commande.modele_nom}' est maintenant : {commande.get_statut_display()}",
            {"commande_id": str(commande.id), "statut": nouveau_statut}
        )

        # Automatisation : Création d'une livraison quand une commande est prête
        if nouveau_statut == 'PRET':
            from apps.logistique.models import Livraison
            Livraison.objects.get_or_create(
                commande=commande,
                defaults={'statut': 'EN_ATTENTE_LIVREUR'}
            )
            # Notification aux livreurs
            NotificationService.broadcast_to_role(
                'LIVREUR',
                "Nouvelle livraison disponible",
                f"Une commande est prête à être récupérée à l'atelier '{commande.atelier.nom}'."
            )


        return Response(CommandeSerializer(commande).data)