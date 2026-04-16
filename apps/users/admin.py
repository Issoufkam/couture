from .models import CustomUser, UserLocation, DeviceToken

# ... (existing content)

admin.site.register(UserLocation)

@admin.register(DeviceToken)
class DeviceTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'token', 'platform', 'created_at']
    list_filter = ['platform']
    search_fields = ['user__username', 'token']

admin.site.site_header = 'Mon Couturier Administration'
admin.site.site_title = 'Mon Couturier'
admin.site.index_title = 'Tableau de bord'

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    # On ajoute nos champs personnalisés à l'affichage de l'admin
    fieldsets = list(UserAdmin.fieldsets) + [
        ('Infos Côte d\'Ivoire', {'fields': ('role', 'telephone', 'commune', 'adresse')}),
    ]
    list_display = ['username', 'email', 'role', 'telephone', 'commune', 'is_staff', 'is_active']
    list_filter = ['role', 'commune', 'is_staff', 'is_active']
    search_fields = ['username', 'email', 'telephone', 'commune']
    ordering = ['username']

admin.site.register(UserLocation)