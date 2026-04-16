import uuid
import random
import string
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


def generer_code_otp(longueur=6) -> str:
    """Génère un code OTP numérique."""
    return ''.join(random.choices(string.digits, k=longueur))


class OTPVerification(models.Model):
    """
    Stocke les codes OTP générés pour la vérification par numéro de téléphone.
    Un OTP est valide 10 minutes et ne peut être utilisé qu'une seule fois.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    telephone = models.CharField(max_length=20)
    code = models.CharField(max_length=8, default=generer_code_otp)
    est_utilise = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def est_valide(self) -> bool:
        """Un OTP est valide 10 minutes après sa création."""
        return not self.est_utilise and timezone.now() < (self.created_at + timedelta(minutes=10))

    def __str__(self):
        return f"OTP {self.code} pour {self.telephone} - Valide: {self.est_valide()}"
