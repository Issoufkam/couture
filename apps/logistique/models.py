from django.db import models
import uuid
from apps.confections.models import Commande
from django.conf import settings

class Livraison(models.Model):
    STATUTS = [
        ('EN_ATTENTE_LIVREUR', 'En attente d\'un livreur'),
        ('ACCEPTE', 'Accepté par un livreur'),
        ('EN_ROUTE', 'En cours de livraison'),
        ('LIVRE', 'Livré avec succès'),
        ('ECHOUE', 'Livraison échouée'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    commande = models.OneToOneField(Commande, related_name="detail_livraison", on_delete=models.CASCADE)
    livreur = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        related_name="livraisons_effectuees", 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True
    )
    
    statut = models.CharField(max_length=20, choices=STATUTS, default='EN_ATTENTE_LIVREUR')
    frais_livraison = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    date_recuperation = models.DateTimeField(null=True, blank=True)
    date_livraison_effective = models.DateTimeField(null=True, blank=True)
    
    notes = models.TextField(blank=True, null=True, help_text="Notes pour le livreur ou feedback client")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Livraison {self.id} - Commande {self.commande.id} - Statut: {self.statut}"
