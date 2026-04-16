from django.contrib import admin
from .models import Livraison

@admin.register(Livraison)
class LivraisonAdmin(admin.ModelAdmin):
    list_display = ['id', 'commande', 'livreur', 'statut', 'frais_livraison', 'created_at']
    list_filter = ['statut', 'livreur']
    search_fields = ['commande__id', 'livreur__username', 'notes']
    readonly_fields = ['created_at', 'updated_at']
