from django.db import models
import uuid
from apps.ateliers.models import Atelier

class Categorie(models.Model):
    """Catégories globales pour classer les modèles (ex: Dame, Homme, Enfant)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.nom

class ModeleCouture(models.Model):
    """Modèles de tenues proposés par un atelier spécifique."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    atelier = models.ForeignKey(Atelier, related_name="modeles_catalogue", on_delete=models.CASCADE)
    categorie = models.ForeignKey(Categorie, related_name="modeles", on_delete=models.SET_NULL, null=True)
    
    nom = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='catalogue/modeles/', blank=True, null=True)
    prix_indicatif = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    temps_confection_estime = models.PositiveIntegerField(help_text="En jours", default=3)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.nom} ({self.atelier.nom})"
