from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils.dateparse import parse_datetime
from django.utils import timezone
from django.db import transaction

from apps.users.models import CustomUser, StaffProfile
from apps.users.serializers import UserSerializer, StaffProfileSerializer
from apps.ateliers.models import Atelier, Affectation
from apps.ateliers.serializers import AtelierSerializer, AffectationSerializer
from apps.confections.models import Commande, EtapeProduction, PhotoTissu
from apps.confections.serializers import CommandeSerializer, EtapeProductionSerializer, PhotoTissuSerializer
from apps.paiements.models import Transaction
from apps.paiements.serializers import TransactionSerializer
from apps.catalogues.models import Categorie, ModeleCouture
from apps.catalogues.serializers import CategorieSerializer, ModeleCoutureSerializer
from apps.logistique.models import Livraison
from apps.logistique.serializers import LivraisonSerializer
from apps.feedbacks.models import NoteAtelier
from apps.feedbacks.views_serializers import NoteAtelierSerializer
from apps.chat.models import MessageChat
from apps.chat.serializers import MessageChatSerializer


class SyncView(APIView):
    """
    Moteur de synchronisation bidirectionnelle pour WatermelonDB.
    Gère le Pull (GET) et le Push (POST) pour plusieurs modèles.
    """
    permission_classes = [IsAuthenticated]

    # Registre des modèles synchronisables: { 'key_watermelon': (Model, Serializer) }
    SYNC_MODELS = {
        'users': (CustomUser, UserSerializer),
        'staff_profiles': (StaffProfile, StaffProfileSerializer),
        'ateliers': (Atelier, AtelierSerializer),
        'affectations': (Affectation, AffectationSerializer),
        'commandes': (Commande, CommandeSerializer),
        'etapes': (EtapeProduction, EtapeProductionSerializer),
        'photos_tissus': (PhotoTissu, PhotoTissuSerializer),
        'transactions': (Transaction, TransactionSerializer),
        'categories': (Categorie, CategorieSerializer),
        'modeles_catalogue': (ModeleCouture, ModeleCoutureSerializer),
        'livraisons': (Livraison, LivraisonSerializer),
        'avis': (NoteAtelier, NoteAtelierSerializer),
        'messages_chat': (MessageChat, MessageChatSerializer),
    }

    def get(self, request):
        last_pulled_at = request.query_params.get('last_pulled_at')
        if last_pulled_at == '0' or not last_pulled_at:
            dt_filter = None
        else:
            try:
                # Gère le timestamp en ms (WatermelonDB) ou string ISO
                if last_pulled_at.isdigit():
                    dt_filter = timezone.datetime.fromtimestamp(int(last_pulled_at) / 1000.0, tz=timezone.utc)
                else:
                    dt_filter = parse_datetime(last_pulled_at)
            except (ValueError, TypeError):
                dt_filter = None

        changes = {}
        for key, (model, serializer_class) in self.SYNC_MODELS.items():
            changes[key] = self.get_model_changes(key, model, serializer_class, dt_filter, request.user)

        return Response({
            'changes': changes,
            'timestamp': int(timezone.now().timestamp() * 1000)
        })

    def post(self, request):
        """
        Push local changes from mobile to server.
        Uses serializers to validate and persist the data.
        """
        changes = request.data.get('changes', {})
        
        with transaction.atomic():
            for key, model_changes in changes.items():
                if key not in self.SYNC_MODELS:
                    continue
                    
                model, serializer_class = self.SYNC_MODELS[key]
                
                # Create and Update
                for remote_data in model_changes.get('created', []) + model_changes.get('updated', []):
                    # We use the serializer to handle creation or update based on 'id'
                    instance = model.objects.filter(id=remote_data.get('id')).first()
                    serializer = serializer_class(instance, data=remote_data, partial=True)
                    if serializer.is_valid():
                        serializer.save()
                    else:
                        # Log error or skip? 
                        # In production, we should probably return 400 or a specific error block
                        pass

                # Delete (Soft Delete)
                for remote_id in model_changes.get('deleted', []):
                    model.objects.filter(id=remote_id).update(deleted_at=timezone.now())

        return Response({"status": "ok"}, status=200)

    def get_model_changes(self, key, model, serializer_class, dt_filter, user):
        """Récupère les objets créés/modifiés et supprimés depuis dt_filter avec sécurité par rôle."""
        queryset = model.objects.all()
        
        # Filtre par propriété (Client n'a accès qu'à ses propres données)
        if hasattr(model, 'client') and user.role == 'CLIENT':
            queryset = queryset.filter(client=user)
        
        # Filtrage par Atelier (Tailleur/Employé)
        if user.role in ['TAILLEUR', 'EMPLOYE']:
            if key == 'ateliers':
                if user.role == 'TAILLEUR':
                    queryset = queryset.filter(chef_atelier=user)
                else:
                    queryset = queryset.filter(affectations__employe=user).distinct()
            elif key == 'commandes':
                queryset = queryset.filter(atelier__chef_atelier=user) if user.role == 'TAILLEUR' else queryset.filter(atelier__affectations__employe=user).distinct()
            elif key == 'transactions':
                queryset = queryset.filter(commande__atelier__chef_atelier=user)
            elif key == 'etapes':
                queryset = queryset.filter(commande__atelier__chef_atelier=user) if user.role == 'TAILLEUR' else queryset.filter(commande__atelier__affectations__employe=user).distinct()
            elif key == 'affectations' and user.role == 'TAILLEUR':
                queryset = queryset.filter(atelier__chef_atelier=user)
            elif key == 'modeles_catalogue' and user.role != 'CLIENT':
                # Les artisans ne synchronisent que les modèles de leur propre atelier
                queryset = queryset.filter(atelier__chef_atelier=user) if user.role == 'TAILLEUR' else queryset.filter(atelier__affectations__employe=user).distinct()
            elif key == 'livraisons':
                if user.role == 'LIVREUR':
                    # Un livreur voit les livraisons en attente OU celles qui lui sont assignées
                    queryset = queryset.filter(models.Q(statut='EN_ATTENTE_LIVREUR') | models.Q(livreur=user))
                elif user.role == 'CLIENT':
                    queryset = queryset.filter(commande__client=user)
                elif user.role == 'TAILLEUR':
                    queryset = queryset.filter(commande__atelier__chef_atelier=user)
            elif key == 'avis':
                # Les avis sont publics
                pass
            elif key == 'messages_chat':
                if user.role == 'CLIENT':
                    queryset = queryset.filter(commande__client=user)
                elif user.role == 'TAILLEUR':
                    queryset = queryset.filter(commande__atelier__chef_atelier=user)

        if dt_filter:
            queryset = queryset.filter(updated_at__gt=dt_filter)

        created_updated = queryset.filter(deleted_at__isnull=True)
        deleted = queryset.filter(deleted_at__isnull=False).values_list('id', flat=True)

        return {
            'created': serializer_class(created_updated, many=True).data,
            'updated': [], # Watermelon regroupe souvent created/updated dans 'created' au premier pull
            'deleted': list(deleted)
        }
