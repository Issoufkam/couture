from django.contrib.admin import AdminSite
from django.db.models import Count, Q, Sum
from django.template.response import TemplateResponse
from django.urls import path
from django.views.decorators.cache import never_cache
from apps.confections.models import Commande, EtapeProduction
from apps.users.models import CustomUser
from apps.ateliers.models import Atelier
from apps.paiements.models import Transaction

class MonCouturierAdminSite(AdminSite):
    site_header = 'Mon Couturier Administration'
    site_title = 'Mon Couturier'
    index_title = 'Tableau de bord'
    login_template = 'admin/login.html'
    
    @never_cache
    def login(self, request, extra_context=None):
        """Personnalisé page de connexion"""
        context = {
            'title': 'Se connecter',
            'site_header': self.site_header,
            'site_title': self.site_title,
        }
        if extra_context:
            context.update(extra_context)
        
        return TemplateResponse(
            request,
            'admin/login.html',
            context,
            using=self.template_engine,
        )
    
    def index(self, request, extra_context=None):
        """Ajouter les statistiques personnalisées au dashboard"""
        
        # Comptes généraux
        total_users = CustomUser.objects.count()
        total_ateliers = Atelier.objects.count()
        total_commandes = Commande.objects.count()
        total_transactions = Transaction.objects.count()
        
        # Commandes par statut
        commandes_en_cours = Commande.objects.filter(statut='EN_COURS').count()
        commandes_terminees = Commande.objects.filter(statut='TERMINEE').count()
        commandes_en_attente = Commande.objects.filter(statut='EN_ATTENTE').count()
        
        # Paiements
        total_avances = Commande.objects.aggregate(Sum('avance_payee'))['avance_payee__sum'] or 0
        
        # Étapes de production
        etapes_en_cours = EtapeProduction.objects.filter(statut='EN_COURS').count()
        etapes_terminees = EtapeProduction.objects.filter(statut='TERMINEE').count()
        
        # Utilisateurs actifs
        users_staff = CustomUser.objects.filter(is_staff=True).count()
        users_employes = CustomUser.objects.filter(role='EMPLOYE').count()
        users_clients = CustomUser.objects.filter(role='CLIENT').count()
        
        # Données pour le dashboard
        extra_context = extra_context or {}
        extra_context.update({
            'total_users': total_users,
            'total_ateliers': total_ateliers,
            'total_commandes': total_commandes,
            'total_transactions': total_transactions,
            'commandes_en_cours': commandes_en_cours,
            'commandes_terminees': commandes_terminees,
            'commandes_en_attente': commandes_en_attente,
            'total_avances': total_avances,
            'etapes_en_cours': etapes_en_cours,
            'etapes_terminees': etapes_terminees,
            'users_staff': users_staff,
            'users_employes': users_employes,
            'users_clients': users_clients,
        })
        
        return super().index(request, extra_context)

admin_site = MonCouturierAdminSite()
