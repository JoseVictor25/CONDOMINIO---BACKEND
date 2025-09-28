from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid
from django.db.models import JSONField

import uuid
from django.db import models

User = settings.AUTH_USER_MODEL

class SensorEvent(models.Model):
    """
    Telemetría cruda: accesos, cámaras, sensores (puertas), etc.
    Ej: type='access', source='Garita Principal', payload={...}
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    type = models.CharField(max_length=30)              # access, camera, door, auth, etc.
    source = models.CharField(max_length=100)           # Garita Principal, Cam-01, Door-A
    occurred_at = models.DateTimeField(default=timezone.now)
    payload = JSONField(default=dict, blank=True)       # libre: { user_id, action, plate, scoreML, ...}
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["type", "source", "occurred_at"])]

    def __str__(self):
        return f"{self.type}@{self.source} {self.occurred_at:%Y-%m-%d %H:%M:%S}"

class AnomalyRule(models.Model):
    """
    Reglas declarativas simples (filtros y parámetros).
    Ejemplos:
      - intentos_login_fallidos > N en T min
      - acceso_fuera_de_horario (22:00-06:00)
      - puerta_abierta_mas_de (segundos)
      - alerta_camara (loitering, tailgating)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=120)
    tipo = models.CharField(max_length=40)          # failed_logins, off_hours_access, door_open_too_long, camera_flag
    params = JSONField(default=dict, blank=True)    # {threshold:3, window_min:5, ...}
    activo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

class AnomalyEvent(models.Model):
    """
    Resultado de la detección (por regla o IA).
    """
    class Estado(models.TextChoices):
        NUEVA = "nueva", "Nueva"
        ACK   = "ack",   "Reconocida"
        RES   = "res",   "Resuelta"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    rule = models.ForeignKey(AnomalyRule, on_delete=models.SET_NULL, null=True, blank=True)
    related_events = models.ManyToManyField(SensorEvent, blank=True)
    titulo = models.CharField(max_length=160)
    detalle = JSONField(default=dict, blank=True)
    score = models.FloatField(default=0.0)          # “IA score” (0-1)
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.NUEVA)
    created_at = models.DateTimeField(auto_now_add=True)
    acknowledged_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="anom_ack")
    resolved_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="anom_res")
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_estado_display()}] {self.titulo}"
    


class Zona(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=120, unique=True)
    ubicacion = models.CharField(max_length=200, blank=True)
    descripcion = models.TextField(blank=True, default="")
    estado = models.CharField(
        max_length=15,
        choices=[("activa", "Activa"), ("inactiva", "Inactiva")],
        default="activa",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class CamaraVigilancia(models.Model):
    class Tipo(models.TextChoices):
        FIJA = "fija", "Fija"
        PTZ = "ptz", "PTZ"
        LPR = "lpr", "LPR / OCR"
        DOOR = "door", "Puerta"

    class Health(models.TextChoices):
        OK = "ok", "OK"
        WARN = "warn", "Advertencia"
        DOWN = "down", "Caída"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=120)
    ip = models.GenericIPAddressField(protocol="IPv4", null=True, blank=True)
    rtsp_url = models.CharField(max_length=300, blank=True, default="")
    tipo = models.CharField(max_length=10, choices=Tipo.choices, default=Tipo.FIJA)
    zona = models.ForeignKey(Zona, on_delete=models.SET_NULL, null=True, blank=True, related_name="camaras")
    activa = models.BooleanField(default=True)
    health_status = models.CharField(max_length=10, choices=Health.choices, default=Health.OK)
    ultima_revision = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "nombre"]
        unique_together = [("nombre", "ip")]

    def __str__(self):
        return f"{self.nombre} ({self.tipo})"


