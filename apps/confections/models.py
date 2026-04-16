from decimal import Decimal

from django.db import models
import uuid
from django.conf import settings
from django.utils import timezone
from apps.ateliers.models import Atelier

# Create your models here.
STATUTS = [
    ('EN_COURS', 'En cours'),
    ('TERMINE', 'Terminé'),
    ('ANNULE', 'Annulé'),
    ('ATTENTE_TISSU', 'En attente'),
    ('COUPE', 'En cours de coupe'),
    ('BRODERIE', 'En cours de broderie'),
    ('PIQUAGE', 'En cours de piquage'),
    ('FINITION', 'En cours de finition'),
    ('LIVRAISON', 'En cours de livraison'),
    ('PRET', 'Vetement prêt'),
    ('ESSAYAGE', 'Pret pour essayage')
]

class Commande(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="commandes_client", on_delete=models.CASCADE)
    atelier = models.ForeignKey(Atelier, related_name="commandes_atelier", on_delete=models.CASCADE)
    mesures_details = models.JSONField(
        default=dict,
        help_text="Détails des mesures du client, stockés au format JSON"
    )

    modele_nom = models.CharField(max_length=255, help_text="Nom du modèle choisi par le client")
    avance_payee = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    prix_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    statut = models.CharField(max_length=20, choices=STATUTS, default='EN_COURS')
    date_commande = models.DateTimeField(default=timezone.now)
    date_livraison_prevue = models.DateField(blank=True, null=True)
    photo_reference = models.ImageField(upload_to='references/', blank=True, null=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_commande']

    def get_statut_display(self) -> str:
        """Return the human-readable statut display."""
        return dict(STATUTS).get(self.statut, self.statut)
    
    def __str__(self):
        return f"Commande {self.modele_nom} - {self.client.username} - Statut: {self.get_statut_display()}"


class EtapeProduction(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    commande = models.ForeignKey('confections.Commande', related_name='etapes_production', on_delete=models.CASCADE)
    nom_etape = models.CharField(max_length=100, help_text="Nom de l'étape de production")
    statut = models.CharField(max_length=20, choices=STATUTS, default='EN_COURS')
    date_debut = models.DateTimeField(auto_now_add=True)
    date_fin = models.DateTimeField(blank=True, null=True)
    employe_responsable = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="etapes_responsable", on_delete=models.SET_NULL, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    
    def get_statut_display(self) -> str:
        """Return the human-readable statut display."""
        return dict(STATUTS).get(self.statut, self.statut)
    
    def __str__(self):
        return f"Étape: {self.nom_etape} - Statut: {self.get_statut_display()}"


class PhotoTissu(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    commande = models.ForeignKey(Commande, related_name='photos_tissus', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='tissus/')
    description = models.CharField(max_length=255, blank=True, null=True, help_text="Couleur, motif, type de tissu etc.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Tissu pour Commande {self.commande.modele_nom}"