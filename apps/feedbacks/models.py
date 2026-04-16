from django.db import models
from django.conf import settings
import uuid
from apps.ateliers.models import Atelier
from apps.confections.models import Commande

class NoteAtelier(models.Model):
    """Notation d'un atelier par un client après une commande terminée."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="avis_donnes")
    atelier = models.ForeignKey(Atelier, on_delete=models.CASCADE, related_name="notes")
    commande = models.OneToOneField(Commande, on_delete=models.CASCADE, related_name="avis")
    
    note = models.PositiveSmallIntegerField(help_text="De 1 à 5")
    commentaire = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['auteur', 'commande']

    def __str__(self):
        return f"Note {self.note}/5 pour {self.atelier.nom} par {self.auteur.username}"
