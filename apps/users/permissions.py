from rest_framework import permissions

class IsClient(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'CLIENT')

class IsChefAtelier(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'TAILLEUR')

class IsEmploye(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'EMPLOYE')

class IsLivreur(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'LIVREUR')

class IsOwnerOrAtelier(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object (Clients)
    or the Chef d'Atelier where the object is assigned to access it.
    """
    def has_object_permission(self, request, view, obj):
        # Admin or Superuser passes everything
        if request.user.is_staff or request.user.is_superuser:
            return True

        if hasattr(obj, 'client') and request.user == obj.client:
            return True
            
        # Chef d'atelier scope
        if hasattr(obj, 'atelier') and request.user.role == 'TAILLEUR':
            # Check if the user is the chef for this exact atelier
            if hasattr(obj.atelier, 'chef_atelier') and request.user == obj.atelier.chef_atelier:
                return True
                
        # For PhotoTissu which links to commande
        if hasattr(obj, 'commande'):
            if request.user == obj.commande.client:
                return True
            if request.user.role == 'TAILLEUR' and hasattr(obj.commande.atelier, 'chef_atelier'):
                if request.user == obj.commande.atelier.chef_atelier:
                    return True

        return False
