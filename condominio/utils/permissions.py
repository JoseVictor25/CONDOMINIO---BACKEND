 
from rest_framework.permissions import BasePermission

class IsAdministrador(BasePermission):
    """Permiso para administradores"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.roles.filter(rol__nombre='Administrador').exists()

class IsPropietario(BasePermission):
    """Permiso para propietarios"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and hasattr(request.user, 'propietario')

class IsInquilino(BasePermission):
    """Permiso para inquilinos"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and hasattr(request.user, 'inquilino')

class IsPersonal(BasePermission):
    """Permiso para personal"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and hasattr(request.user, 'personal')
