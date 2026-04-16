from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status, generics, viewsets, permissions
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import CustomUser, StaffProfile, OTPVerification, DeviceToken
from .serializers import (
    CustomTokenObtainPairSerializer,
    RegisterSerializer,
    UserSerializer,
    StaffProfileSerializer,
    DeviceTokenSerializer,
)


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class RegisterView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


# ===========================================================
# A — Liste des Artisans disponibles (pour le Tailleur)
# ===========================================================
class ArtisanListView(generics.ListAPIView):
    """
    Permet à un Chef Atelier de lister les artisans disponibles.
    Filtres possibles via querystring: ?commune=Cocody&specialite=Coupeur
    """
    serializer_class = StaffProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = StaffProfile.objects.filter(disponibilite=True).select_related('user')
        commune = self.request.query_params.get('commune')
        specialite = self.request.query_params.get('specialite')
        if commune:
            queryset = queryset.filter(user__commune__icontains=commune)
        if specialite:
            queryset = queryset.filter(specialite__icontains=specialite)
        return queryset


class MonProfilArtisanView(APIView):
    """
    Permet à un employé de voir ou mettre à jour son propre profil artisan (StaffProfile).
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile, _ = StaffProfile.objects.get_or_create(user=request.user)
        return Response(StaffProfileSerializer(profile).data)

    def patch(self, request):
        profile, _ = StaffProfile.objects.get_or_create(user=request.user)
        serializer = StaffProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class CheckTelephoneView(APIView):
    """
    Permet au Chef Atelier de vérifier si un numéro est déjà enregistré
    avant de proposer un recrutement à quelqu'un lors d'un entretien.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        telephone = request.query_params.get('telephone')
        if not telephone:
            return Response({"detail": "Paramètre 'telephone' requis."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = CustomUser.objects.get(telephone=telephone)
            profile, _ = StaffProfile.objects.get_or_create(user=user)
            return Response({
                "existe": True,
                "data": StaffProfileSerializer(profile).data
            })
        except CustomUser.DoesNotExist:
            return Response({"existe": False})


# ===========================================================
# C — OTP : vérification du numéro de téléphone
# ===========================================================
class RequestOTPView(APIView):
    """
    Étape 1: Le client envoie son numéro. Le backend génère un OTP.
    En production, ce code sera envoyé par SMS via l'API Wave ou un prestataire SMS (ex: Twilio, Infobip).
    POUR LE DEV, le code est retourné directement dans la réponse.
    POST /api/users/otp/request/
    Body: {"telephone": "+2250708xxxxxx"}
    """
    permission_classes = []

    def post(self, request):
        telephone = request.data.get('telephone')
        if not telephone:
            return Response({"detail": "Le numéro de téléphone est requis."}, status=status.HTTP_400_BAD_REQUEST)

        # Invalider les anciens OTP pour ce numéro
        OTPVerification.objects.filter(telephone=telephone, est_utilise=False).update(est_utilise=True)

        otp = OTPVerification.objects.create(telephone=telephone)

        # TODO (Production): envoyer le code par SMS ici
        # sms_service.send(telephone, f"Votre code Mon Couturier: {otp.code}")

        return Response(
            {"message": "Code OTP envoyé.", "dev_code": otp.code},  # Retirer dev_code en prod
            status=status.HTTP_201_CREATED
        )


class VerifyOTPView(APIView):
    """
    Étape 2 : L'utilisateur soumet le code reçu. Si valide, un JWT est délivré.
    Le compte est créé automatiquement s'il n'existe pas encore.
    POST /api/users/otp/verify/
    Body: {"telephone": "+2250708xxxxxx", "code": "123456"}
    """
    permission_classes = []

    def post(self, request):
        from rest_framework_simplejwt.tokens import RefreshToken
        telephone = request.data.get('telephone')
        code = request.data.get('code')

        if not telephone or not code:
            return Response({"detail": "Numéro et code OTP requis."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            otp = OTPVerification.objects.filter(
                telephone=telephone, code=code, est_utilise=False
            ).latest('created_at')
        except OTPVerification.DoesNotExist:
            return Response({"detail": "Code OTP invalide."}, status=status.HTTP_400_BAD_REQUEST)

        if not otp.est_valide():
            return Response({"detail": "Ce code OTP a expiré (10 min)."}, status=status.HTTP_400_BAD_REQUEST)

        # Marquer l'OTP comme utilisé
        otp.est_utilise = True
        otp.save()

        # Créer ou récupérer le compte via le Manager (normalise le numéro +225)
        try:
            user = CustomUser.objects.get(telephone=telephone)
            created = False
        except CustomUser.DoesNotExist:
            user = CustomUser.objects.create_user(
                telephone=telephone,
                username=telephone,
                password=None  # Compte OTP-only, pas de mot de passe
            )
            user.set_unusable_password()
            user.save()
            created = True

        # Délivrer les tokens JWT
        refresh = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserSerializer(user).data,
            "nouveau_compte": created
        })


class DeviceTokenViewSet(viewsets.ModelViewSet):
    """Enregistrement des tokens FCM/Expo pour les notifications push."""
    serializer_class = DeviceTokenSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return DeviceToken.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        # On évite les doublons de tokens pour un même utilisateur
        DeviceToken.objects.filter(token=serializer.validated_data.get('token')).delete()
        serializer.save(user=self.request.user)

