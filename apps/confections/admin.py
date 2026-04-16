from django.contrib import admin
from .models import Commande, EtapeProduction, PhotoTissu

class PhotoTissuInline(admin.TabularInline):
    model = PhotoTissu
    extra = 1

@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    inlines = [PhotoTissuInline]
    list_display = ['id', 'client', 'modele_nom', 'atelier', 'statut', 'avance_payee', 'date_commande', 'date_livraison_prevue']
    list_filter = ['statut', 'atelier', 'modele_nom']
    search_fields = ['client__username', 'client__telephone', 'modele_nom']
    date_hierarchy = 'date_commande'

@admin.register(EtapeProduction)
class EtapeProductionAdmin(admin.ModelAdmin):
    list_display = ['nom_etape', 'commande', 'statut', 'employe_responsable', 'date_debut']
    list_filter = ['statut', 'employe_responsable']
    search_fields = ['nom_etape', 'commande__modele_nom', 'employe_responsable__username']
