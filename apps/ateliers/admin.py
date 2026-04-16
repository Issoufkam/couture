from django.contrib import admin
from .models import Atelier, Affectation

@admin.register(Atelier)
class AtelierAdmin(admin.ModelAdmin):
    list_display = ['nom', 'commune', 'chef_atelier', 'telephone_atelier', 'created_at']
    list_filter = ['commune', 'chef_atelier']
    search_fields = ['nom', 'commune', 'chef_atelier__username']
    date_hierarchy = 'created_at'
    ordering = ['nom']

@admin.register(Affectation)
class AffectationAdmin(admin.ModelAdmin):
    list_display = ['atelier', 'employe', 'role_technique', 'date_arrivee']
    list_filter = ['role_technique', 'atelier']
    search_fields = ['employe__username', 'atelier__nom']
    ordering = ['-date_arrivee']
