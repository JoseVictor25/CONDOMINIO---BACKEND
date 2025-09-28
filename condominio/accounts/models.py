# accounts/models.py - VERSIÓN CORREGIDA
from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid

class User(AbstractUser):
    """Usuario personalizado basado en AbstractUser"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    registro_facial = models.TextField(blank=True, null=True)
    carnet = models.CharField(max_length=20, unique=True, null=True, blank=True)
    estado = models.CharField(
        max_length=20,
        choices=[
            ('activo', 'Activo'),
            ('inactivo', 'Inactivo'),
            ('suspendido', 'Suspendido')
        ],
        default='activo'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # CRÍTICO: Agregar estos campos para evitar conflictos
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='custom_user_set',
        related_query_name='custom_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='custom_user_permissions_set',
        related_query_name='custom_user_permissions',
    )

    def __str__(self):
        return f"{self.username} - {self.get_full_name()}"

class Rol(models.Model):
    """Roles del sistema"""
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(blank=True)
    
    def __str__(self):
        return self.nombre

class Permisos(models.Model):
    """Permisos específicos del sistema"""
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    
    def __str__(self):
        return self.nombre

class RolUsuario(models.Model):
    """Relación entre usuarios y roles"""
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='roles')
    rol = models.ForeignKey(Rol, on_delete=models.CASCADE, related_name='usuarios')
    permisos = models.ManyToManyField(Permisos, blank=True)
    
    class Meta:
        unique_together = ('usuario', 'rol')