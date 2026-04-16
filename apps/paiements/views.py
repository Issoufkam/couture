from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Transaction
from .serializers import TransactionSerializer
from apps.users.permissions import IsChefAtelier


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.filter(deleted_at__isnull=True).order_by('-created_at')
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    # Seul le Chef d'Atelier peut créer ou modifier. Jamais supprimer (données comptables).
    http_method_names = ['get', 'post', 'patch', 'head', 'options']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'CLIENT':
            return Transaction.objects.filter(
                commande__client=user, deleted_at__isnull=True
            ).order_by('-created_at')
        elif user.role == 'TAILLEUR':
            return Transaction.objects.filter(
                commande__atelier__chef_atelier=user, deleted_at__isnull=True
            ).order_by('-created_at')
        return super().get_queryset()

    def create(self, request, *args, **kwargs):
        """Seul un Chef d'Atelier peut enregistrer un paiement."""
        if request.user.role not in ['TAILLEUR', 'EMPLOYE'] and not request.user.is_staff:
            return Response(
                {"detail": "Seul un Chef d'Atelier peut enregistrer un paiement."},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """La suppression de transactions est interdite (intégrité comptable)."""
        return Response(
            {"detail": "La suppression de transactions est interdite."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )
