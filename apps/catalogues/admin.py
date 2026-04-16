from django.contrib import admin
from django.utils.html import format_html
from .models import Categorie, ModeleCouture

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ['nom', 'id']
    search_fields = ['nom']

@admin.register(ModeleCouture)
class ModeleCoutureAdmin(admin.ModelAdmin):
    list_display = ['image_preview', 'nom', 'atelier', 'categorie', 'prix_indicatif', 'created_at']
    list_filter = ['atelier', 'categorie', 'is_active']
    search_fields = ['nom', 'atelier__nom', 'description']
    
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 45px; height:45px;" />', obj.image.url)
        return "-"
    image_preview.short_description = 'Aperçu'
