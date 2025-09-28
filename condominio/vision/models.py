from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid

User = settings.AUTH_USER_MODEL

class Zone(models.Model):
    """Zonas del condominio (para reglas, reportes y filtros)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True, default="")
    activa = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.nombre

class Camera(models.Model):
    """Cámaras físicas o lógicas (stream)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=100)
    zona = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True, blank=True, related_name="camaras")
    ubicacion = models.CharField(max_length=150, blank=True, default="")
    api_key = models.CharField(max_length=64, unique=True)  # para enviar eventos (edge/microservicio)
    activa = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = [("nombre", "ubicacion")]
    def __str__(self): return f"{self.nombre} ({self.ubicacion})"

class CameraEvent(models.Model):
    """
    Evento crudo de detección que llega desde la cámara o microservicio de CV.
    """
    class Label(models.TextChoices):
        PERRO_SUELTO      = "perro_suelto", "Perro suelto"
        AUTO_MAL_EST      = "auto_mal_estacionado", "Auto mal estacionado"
        LOITERING         = "loitering", "Merodeo"
        INTRUSION         = "intrusion", "Intrusión"
        BASURA            = "basura", "Basura/Residuo"
        OTRO              = "otro", "Otro"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    camara = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name="eventos")
    label = models.CharField(max_length=32, choices=Label.choices)
    score = models.FloatField(default=0.0)  # confianza del modelo
    occurred_at = models.DateTimeField(default=timezone.now)
    snapshot = models.ImageField(upload_to="vision/snapshots/", null=True, blank=True)  # imagen opcional
    meta = models.JSONField(default=dict, blank=True)  # bbox, mask, plate, etc.
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["label", "occurred_at"]),
            models.Index(fields=["camara", "occurred_at"]),
        ]
        ordering = ["-occurred_at"]

    def __str__(self):
        return f"{self.label} @ {self.camara} ({self.score:.2f})"

class Incident(models.Model):
    """
    Incidente “curado”: lo que ve Seguridad. Uno o varios CameraEvent lo disparan.
    """
    class Estado(models.TextChoices):
        NUEVO  = "nuevo", "Nuevo"
        ABIERTO= "abierto", "Abierto"
        RESUELTO = "resuelto", "Resuelto"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    zona = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True, blank=True, related_name="incidentes")
    camara = models.ForeignKey(Camera, on_delete=models.SET_NULL, null=True, blank=True)
    label = models.CharField(max_length=32)  # mismo label base (o cluster)
    titulo = models.CharField(max_length=160)
    descripcion = models.TextField(blank=True, default="")
    prioridad = models.IntegerField(default=2)  # 1 alta, 2 media, 3 baja
    score = models.FloatField(default=0.0)  # “severidad” compuesta
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.NUEVO)
    relacionados = models.ManyToManyField(CameraEvent, blank=True)
    asignado_a = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="incidentes_asignados")
    creado_por = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="incidentes_creados")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_estado_display()}] {self.titulo}"

