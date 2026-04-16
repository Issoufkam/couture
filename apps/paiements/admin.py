from django.contrib import admin
from .models import Transaction

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['id', 'commande', 'montant', 'mode_paiement', 'statut', 'reference_externe', 'created_at']
    list_filter = ['statut', 'mode_paiement']
    search_fields = ['commande__id', 'reference_externe']
    readonly_fields = ['montant', 'mode_paiement', 'reference_externe', 'created_at']
    date_hierarchy = 'created_at'
