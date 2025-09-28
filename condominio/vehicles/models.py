from django.db import models
from condominium.models import UnidadHabitacional
import uuid

class Vehiculo(models.Model):
    """Vehículos registrados"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    placa = models.CharField(max_length=10, unique=True)
    marca = models.CharField(max_length=50)
    modelo = models.CharField(max_length=50)
    color = models.CharField(max_length=30)
    unidad_habitacional = models.ForeignKey(UnidadHabitacional, on_delete=models.CASCADE, related_name='vehiculos')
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
        return f"{self.placa} - {self.marca} {self.modelo}"
