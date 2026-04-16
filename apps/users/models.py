from django.db import models
import uuid
import random
import string
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import AbstractUser, BaseUserManager


def generer_code_otp(longueur=6) -> str:
    return ''.join(random.choices(string.digits, k=longueur))


class CustomUserManager(BaseUserManager):
    use_in_migrations = True

    def normalize_phone(self, telephone: str) -> str:
        phone = telephone.strip()
        if phone.startswith('0'):
            phone = '+225' + phone[1:]
        return phone

    def create_user(self, telephone, password=None, **extra_fields):
        if not telephone:
            raise ValueError('Le numéro de téléphone est requis')
        telephone = self.normalize_phone(telephone)
        extra_fields.setdefault('is_active', True)
        user = self.model(telephone=telephone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, telephone, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(telephone, password, **extra_fields)


# Create your models here.
class CustomUser(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    ROLE_CHOICES = [
        ('CLIENT', 'Client'),
        ('TAILLEUR', 'Chef d\'Atelier'),
        ('FOURNISSEUR', 'Vendeur de Tissus'),
        ('LIVREUR', 'Livreur'),
        ('EMPLOYE', 'Employé Atelier'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CLIENT')
    
    telephone = models.CharField(max_length=20, unique=True, blank=True, null=True)
    adresse = models.CharField(max_length=255, blank=True, null=True)
    commune = models.CharField(max_length=100, blank=True, null=True)
    
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    USERNAME_FIELD = 'telephone'
    REQUIRED_FIELDS = ['username', 'email']

    objects = CustomUserManager()
    
    def get_role_display(self) -> str:
        """Return the human-readable role display."""
        return super().get_role_display()  # type: ignore
    
    def __str__(self):
        return f"{self.telephone or self.username} ({self.get_role_display()})"

class StaffProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='staff_profile')
    specialite = models.CharField(max_length=100, blank=True, help_text="Coupeur, Brodeur,  Finisseur")
    disponibilite = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    
# la geolocalisation en temps reel 
class UserLocation(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='position_actuelle')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"Position de {self.user.username} - Active: {self.is_active}"


class OTPVerification(models.Model):
    """
    Code OTP à 6 chiffres pour authentifier un numéro de téléphone.
    Valide 10 minutes, usage unique.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    telephone = models.CharField(max_length=20)
    code = models.CharField(max_length=8, default=generer_code_otp)
    est_utilise = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def est_valide(self) -> bool:
        return not self.est_utilise and timezone.now() < (self.created_at + timedelta(minutes=10))

    def __str__(self):
        return f"OTP {self.code} pour {self.telephone}"

class DeviceToken(models.Model):
    """Stockage des tokens pour les notifications push (FCM, Expo, etc.)"""
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='devices')
    token = models.CharField(max_length=255, unique=True)
    platform = models.CharField(max_length=20, choices=[('ios', 'iOS'), ('android', 'Android'), ('web', 'Web')], default='android')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Appareil {self.platform} de {self.user.username}"