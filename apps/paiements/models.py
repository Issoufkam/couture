import uuid
from django.db import models
from apps.confections.models import Commande

class Transaction(models.Model):
    MODES = [
        ('WAVE', 'Wave'),
        ('OM', 'Orange Money'),
        ('MOMO', 'MTN Moov'),
        ('CASH', 'Espèces (Main à main)'),
    ]
    
    STATUTS = [
        ('PENDING', 'En attente'),
        ('SUCCESS', 'Réussi'),
        ('FAILED', 'Échoué'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name="paiements")
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    mode_paiement = models.CharField(max_length=10, choices=MODES)
    statut = models.CharField(max_length=10, choices=STATUTS, default='PENDING')
    
    # ID de transaction renvoyé par l'opérateur (ex: Wave)
    reference_externe = models.CharField(max_length=255, unique=True, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Pay de {self.montant} FCFA pour Commande {self.commande.id}"