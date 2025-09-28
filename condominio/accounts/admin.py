from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Rol, Permisos, RolUsuario

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin personalizado para User"""
    list_display = ['username', 'email', 'first_name', 'last_name', 'estado', 'created_at']
    list_filter = ['estado', 'is_staff', 'is_active', 'created_at']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'carnet']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Información Adicional', {
            'fields': ('telefono', 'carnet', 'estado', 'registro_facial')
        }),
    )
@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'descripcion']
    search_fields = ['nombre']

@admin.register(Permisos)
class PermisosAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'descripcion']
    search_fields = ['nombre']

@admin.register(RolUsuario)
class RolUsuarioAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'rol']
    list_filter = ['rol']
    filter_horizontal = ['permisos']
    