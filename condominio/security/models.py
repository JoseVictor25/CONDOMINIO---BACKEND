from django.db import models
from accounts.models import User
from condominium.models import UnidadHabitacional
import uuid

class AccesoTag(models.Model):
    """Tags de acceso RFID/NFC"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    codigo = models.CharField(max_length=50, unique=True)
    tipo = models.CharField(
        max_length=20,
        choices=[
            ('rfid', 'RFID'),
            ('nfc', 'NFC'),
            ('qr', 'QR Code')
        ]
    )
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tags', null=True, blank=True)
    unidad_habitacional = models.ForeignKey(UnidadHabitacional, on_delete=models.CASCADE, related_name='tags', null=True, blank=True)
    estado = models.CharField(
        max_length=20,
        choices=[
            ('activo', 'Activo'),
            ('inactivo', 'Inactivo'),
            ('bloqueado', 'Bloqueado')
        ],
        default='activo'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Tag {self.codigo} - {self.tipo}"

class Visitante(models.Model):
    """Registro de visitantes"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=100)
    ci = models.CharField(max_length=20)
    telefono = models.CharField(max_length=20, blank=True)
    fecha_entrada = models.DateTimeField()
    fecha_salida = models.DateTimeField(null=True, blank=True)
    unidad_habitacional = models.ForeignKey(UnidadHabitacional, on_delete=models.CASCADE, related_name='visitantes')
    foto = models.ImageField(upload_to='visitantes/', null=True, blank=True)
    qr_code = models.TextField(blank=True)  # QR generado para el visitante
    estado = models.CharField(
        max_length=20,
        choices=[
            ('esperando', 'Esperando'),
            ('autorizado', 'Autorizado'),
            ('dentro', 'Dentro'),
            ('salio', 'Salió')
        ],
        default='esperando'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.nombre} - {self.unidad_habitacional}"