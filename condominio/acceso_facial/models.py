from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid
from django.contrib.postgres.fields import ArrayField  # si usas Postgres (recomendado)
from django.db.models import JSONField                 # si usas SQLite/MySQL usa JSONField

User = settings.AUTH_USER_MODEL

class AccessTerminal(models.Model):
    """Puntos de acceso (portón, lobby, garita, etc.)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=80)
    ubicacion = models.CharField(max_length=120, blank=True, default="")
    api_key = models.CharField(max_length=64, unique=True)  # para autenticar la terminal
    activo = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} - {self.ubicacion}"

class UserFace(models.Model):
    """Perfil facial del usuario (uno o varios por usuario)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="faces")
    # Opción 1 (DB neutral): JSON con floats
    embedding = JSONField(null=True, blank=True)
    # Opción 2 (solo Postgres): ArrayField(models.FloatField(), size=128, null=True, blank=True)
    imagen_referencia = models.ImageField(upload_to="faces/", null=True, blank=True)
    activo = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["usuario", "activo"])]

    def __str__(self):
        return f"{self.usuario} - Face {self.id}"

class AccessEvent(models.Model):
    """Evento de acceso (verify/identify)"""
    class Metodo(models.TextChoices):
        VERIFY = "verify", "Verify"
        IDENT  = "identify", "Identify"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    terminal = models.ForeignKey(AccessTerminal, on_delete=models.SET_NULL, null=True, related_name="eventos")
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    metodo = models.CharField(max_length=10, choices=Metodo.choices)
    exito = models.BooleanField(default=False)
    score = models.FloatField(null=True, blank=True)
    snapshot = models.ImageField(upload_to="access_snapshots/", null=True, blank=True)
    detalle = models.JSONField(default=dict, blank=True)  # para logs
    creado_en = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-creado_en"]

    def __str__(self):
        who = self.usuario or "desconocido"
        return f"{self.metodo} {who} @ {self.terminal} [{self.exito}]"

