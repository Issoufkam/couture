from django.db import models
from django.conf import settings
import uuid
from apps.confections.models import Commande

class MessageChat(models.Model):
    """Messages échangés entre le client et l'atelier concernant une commande spécifique."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name="messages")
    expediteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="messages_envoyes")
    
    texte = models.TextField()
    image = models.ImageField(upload_to='chat/images/', blank=True, null=True)
    
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Message de {self.expediteur.username} sur commande {self.commande.id}"
