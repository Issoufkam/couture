from django.db import models
import uuid
from django.conf import settings

# Create your models here.
class Atelier(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=255, verbose_name="Nom de l'atelier")
    description = models.CharField(max_length=255)
    chef_atelier = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="atelier_diriges", on_delete=models.CASCADE)
    commune = models.CharField(max_length=50, help_text="Ex: Cocody,Marcory")
    latitude = models.DecimalField(max_digits=9, decimal_places=9, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=9, null=True, blank=True)
    telephone_atelier = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    def __str__(self):
        return f"{self.nom} - {self.commune}"
    
class Affectation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ROLE_WORKFLOW = [
        ('POLYVALENT', 'Polyvalent'),
        ('COUPEUR', 'Coupeur'),
        ('BRODEUR', 'Brodeur'),
        ('PIQUEUR', 'Piqueur'),
        ('FINISSEUR', 'Finisseur'),
    ]
    atelier = models.ForeignKey(Atelier, related_name="affectations", on_delete=models.CASCADE)
    employe = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="employe_affectations", on_delete=models.CASCADE)
    role_technique = models.CharField(max_length=100, choices=ROLE_WORKFLOW, default='POLYVALENT')
    date_arrivee = models.DateField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    class Meta:
        unique_together = ('atelier', 'employe')  # Un employé ne peut être affecté qu'à un seul atelier à la fois
    def __str__(self):
        return f"Affectation de {self.employe.username} à {self.atelier.nom}"