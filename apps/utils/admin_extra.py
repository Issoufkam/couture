from django.contrib import admin
from apps.feedbacks.models import NoteAtelier
from apps.chat.models import MessageChat

@admin.register(NoteAtelier)
class NoteAtelierAdmin(admin.ModelAdmin):
    list_display = ['id', 'auteur', 'atelier', 'note', 'created_at']
    list_filter = ['note', 'atelier']
    search_fields = ['auteur__username', 'commentaire']

@admin.register(MessageChat)
class MessageChatAdmin(admin.ModelAdmin):
    list_display = ['id', 'commande', 'expediteur', 'is_read', 'created_at']
    list_filter = ['is_read']
    search_fields = ['texte', 'expediteur__username']
