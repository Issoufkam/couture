from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Commande, EtapeProduction

@receiver(post_save, sender=Commande)
def create_etapes_production(sender, instance, created, **kwargs):
    if created:
        # Etapes par défaut pour une nouvelle commande
        etapes_defaut = [
            'Coupe',
            'Broderie',
            'Piquage',
            'Finition'
        ]
        etapes_a_creer = [
            EtapeProduction(
                commande=instance,
                nom_etape=nom,
                statut='ATTENTE_TISSU' # Ou 'EN_COURS'
            )
            for nom in etapes_defaut
        ]
        EtapeProduction.objects.bulk_create(etapes_a_creer)
