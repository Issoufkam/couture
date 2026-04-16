from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Categorie, ModeleCouture
from .serializers import CategorieSerializer, ModeleCoutureSerializer
from apps.users.permissions import IsOwnerOrAtelier, IsChefAtelier

class CategorieViewSet(viewsets.ModelViewSet):
    """Accès aux catégories (ex: Dame, Homme). Lecture publique, écriture Admin."""
    queryset = Categorie.objects.filter(deleted_at__isnull=True).order_by('nom')
    serializer_class = CategorieSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]

class ModeleCoutureViewSet(viewsets.ModelViewSet):
    """
    Catalogue de modèles. 
    Tout le monde peut voir. 
    Seul le Chef d'Atelier propriétaire peut modifier ses modèles.
    """
    queryset = ModeleCouture.objects.filter(deleted_at__isnull=True).order_by('-created_at')
    serializer_class = ModeleCoutureSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsOwnerOrAtelier()]

    def get_queryset(self):
        queryset = super().get_queryset()
        atelier_id = self.request.query_params.get('atelier')
        categorie_id = self.request.query_params.get('categorie')
        
        if atelier_id:
            queryset = queryset.filter(atelier_id=atelier_id)
        if categorie_id:
            queryset = queryset.filter(categorie_id=categorie_id)
            
        return queryset

    def perform_create(self, serializer):
        # Sécurité : le tailleur ne peut pas créer un modèle pour un atelier qu'il ne gère pas
        atelier = serializer.validated_data.get('atelier')
        if not self.request.user.is_staff and atelier.chef_atelier != self.request.user:
            raise permissions.exceptions.PermissionDenied("Vous n'êtes pas le gérant de cet atelier.")
        serializer.save()
