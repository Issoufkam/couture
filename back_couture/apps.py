from django.contrib.admin.apps import AdminConfig

class MonCouturierAdminConfig(AdminConfig):
    default_site = 'back_couture.admin.MonCouturierAdminSite'
