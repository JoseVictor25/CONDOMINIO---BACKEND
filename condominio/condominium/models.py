from django.db import models
from accounts.models import User
import uuid


class UnidadHabitacional(models.Model):
    """Unidades habitacionales del condominio"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    numero = models.CharField(max_length=10, unique=True)
    bloque = models.CharField(max_length=10)
    estado = models.CharField(
        max_length=20,
        choices=[
            ('ocupada', 'Ocupada'),
            ('vacante', 'Vacante'),
            ('mantenimiento', 'En Mantenimiento')
        ],
        default='vacante'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('numero', 'bloque')
    
    def __str__(self):
        return f"Bloque {self.bloque} - Unidad {self.numero}"

class Propietario(models.Model):
    """Propietarios de unidades habitacionales"""
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='propietario')
    estado = models.CharField(
        max_length=20,
        choices=[
            ('activo', 'Activo'),
            ('inactivo', 'Inactivo')
        ],
        default='activo'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Propietario: {self.usuario.get_full_name()}"

class Inquilino(models.Model):
    """Inquilinos de unidades habitacionales"""
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='inquilino')
    unidad_habitacional = models.ForeignKey(UnidadHabitacional, on_delete=models.CASCADE, related_name='inquilinos')
    propietario = models.ForeignKey(Propietario, on_delete=models.CASCADE, related_name='inquilinos')
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField(null=True, blank=True)
    estado = models.CharField(
        max_length=20,
        choices=[
            ('activo', 'Activo'),
            ('inactivo', 'Inactivo')
        ],
        default='activo'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Inquilino: {self.usuario.get_full_name()}"

class Integrantes(models.Model):
    """Integrantes/Familia de una unidad habitacional"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20, blank=True)
    registro_facial = models.TextField(blank=True, null=True)
    unidad_habitacional = models.ForeignKey(UnidadHabitacional, on_delete=models.CASCADE, related_name='integrantes')
    relacion = models.CharField(
        max_length=50,
        choices=[
            ('conyuge', 'Cónyuge'),
            ('hijo', 'Hijo/a'),
            ('padre', 'Padre/Madre'),
            ('hermano', 'Hermano/a'),
            ('otro', 'Otro')
        ]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.nombre} - {self.unidad_habitacional}"

class Personal(models.Model):
    """Personal del condominio"""
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='personal')
    ocupacion = models.CharField(max_length=100)
    horario_entrada = models.TimeField()
    horario_salida = models.TimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.usuario.get_full_name()} - {self.ocupacion}"
    
