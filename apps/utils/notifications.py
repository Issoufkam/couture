import logging
from apps.users.models import DeviceToken

logger = logging.getLogger(__name__)

class NotificationService:
    """
    Service centralisé pour l'envoi de notifications push.
    Actuellement en mode 'Mock' (log dans la console). 
    Prêt pour intégration avec firebase-admin ou une autre API.
    """

    @staticmethod
    def send_to_user(user, title, body, data=None):
        """Envoie une notification à tous les appareils d'un utilisateur spécifique."""
        tokens = DeviceToken.objects.filter(user=user).values_list('token', flat=True)
        
        if not tokens:
            logger.info(f"Aucun token trouvé pour l'utilisateur {user.username}. Notification ignorée.")
            return False

        # MOCK : On simule l'envoi
        print(f"\n--- [PUSH NOTIFICATION SENT] ---")
        print(f"Destinataire : {user.username} ({user.role})")
        print(f"Appareils : {list(tokens)}")
        print(f"Titre : {title}")
        print(f"Message : {body}")
        print(f"Données : {data}")
        print(f"---------------------------------\n")
        
        return True

    @staticmethod
    def broadcast_to_role(role, title, body, data=None):
        """Utile pour envoyer une alete à tous les Livreurs ou Tailleurs."""
        from apps.users.models import CustomUser
        users = CustomUser.objects.filter(role=role)
        
        count = 0
        for user in users:
            if NotificationService.send_to_user(user, title, body, data):
                count += 1
        
        return count
