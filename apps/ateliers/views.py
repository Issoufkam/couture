from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.users.models import CustomUser
from .models import Atelier, Affectation
from .serializers import AtelierSerializer, AffectationSerializer


class AtelierViewSet(viewsets.ModelViewSet):
    queryset = Atelier.objects.all().order_by('-created_at')
    serializer_class = AtelierSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'TAILLEUR':
            return Atelier.objects.filter(chef_atelier=user)
        return super().get_queryset()

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def recruter(self, request, pk=None):
        atelier = self.get_object()

        # Vérifier que l'utilisateur est le Chef de cet Atelier
        if atelier.chef_atelier != request.user and not request.user.is_superuser:
            return Response({"detail": "Vous n'êtes pas autorisé à recruter pour cet atelier."}, status=status.HTTP_403_FORBIDDEN)

        telephone = request.data.get('telephone')
        role_technique = request.data.get('role_technique', 'POLYVALENT')

        if not telephone:
            return Response({"detail": "Le numéro de téléphone est requis pour recruter un employé."}, status=status.HTTP_400_BAD_REQUEST)

        # Logique de recrutement — username = telephone pour éviter l'erreur unique constraint
        user, created = CustomUser.objects.get_or_create(
            telephone=telephone,
            defaults={'role': 'EMPLOYE', 'username': telephone}
        )
        # S'assurer que le compte devient bien un employé
        if user.role != 'EMPLOYE':
            user.role = 'EMPLOYE'
            user.save()

        affectation, aff_created = Affectation.objects.get_or_create(
            atelier=atelier,
            employe=user,
            defaults={'role_technique': role_technique}
        )

        message = "Employé recruté avec succès." if aff_created else "L'employé fait déjà partie de cet atelier."
        
        return Response({
            "status": message, 
            "user_id": user.id,
            "telephone": user.telephone,
            "affectation_id": affectation.id,
            "nouveau_compte": created
        }, status=status.HTTP_200_OK)


class AffectationViewSet(viewsets.ModelViewSet):
    queryset = Affectation.objects.all().order_by('-date_arrivee')
    serializer_class = AffectationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'TAILLEUR':
            return Affectation.objects.filter(atelier__chef_atelier=user).order_by('-date_arrivee')
        if user.role == 'EMPLOYE':
            return Affectation.objects.filter(employe=user).order_by('-date_arrivee')
        return super().get_queryset()
