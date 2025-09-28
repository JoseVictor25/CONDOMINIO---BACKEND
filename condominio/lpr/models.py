from django.db import models
import uuid, io, base64
from django.db import models
from django.utils import timezone
from django.core.files.base import ContentFile
from django.conf import settings

# Ajusta este import a tu app real de vehículos
#from vehicles.models import Vehicles   # <-- cámbialo si tu app se llama distinto

User = settings.AUTH_USER_MODEL


class CamaraVigilancia(models.Model):
    """Opcional: cámara asociada al evento LPR."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=80)
    ubicacion = models.CharField(max_length=120, blank=True)
    activa = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


class LprEvent(models.Model):
    """Evento de OCR/LPR (detección de placa)."""
    class MatchStatus(models.TextChoices):
        DESCONOCIDO = "desconocido", "Desconocido"
        VINCULADO   = "vinculado",   "Vinculado"
        INACTIVO    = "inactivo",    "Vehículo inactivo"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    placa = models.CharField(max_length=16, db_index=True)
    score = models.FloatField(default=0.0)
    imagen = models.ImageField(upload_to='lpr/events/', blank=True, null=True)
    camera = models.ForeignKey(CamaraVigilancia, null=True, blank=True,
                               on_delete=models.SET_NULL, related_name='lpr_events')
    detectado_en = models.DateTimeField(default=timezone.now)

    #vehiculo = models.ForeignKey(Vehicles, null=True, blank=True,
  #                               on_delete=models.SET_NULL, related_name='lpr_events')

    match_status = models.CharField(max_length=12, choices=MatchStatus.choices,
                                    default=MatchStatus.DESCONOCIDO)
    notas = models.TextField(blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    def attach_image_b64(self, data_url: str):
        """
        Guarda imagen desde un data URL base64 (data:image/jpeg;base64,...)
        """
        if not data_url:
            return
        # Split header
        try:
            header, b64 = data_url.split(',', 1)
        except ValueError:
            b64 = data_url
        raw = base64.b64decode(b64)
        name = f"lpr_{self.id}.jpg"
        self.imagen.save(name, ContentFile(raw), save=False)


class AccessLog(models.Model):
    """Historial de entradas/salidas detectadas (y autorizadas)."""
    class Direccion(models.TextChoices):
        ENTRADA = "entrada", "Entrada"
        SALIDA  = "salida",  "Salida"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
  #  vehiculo = models.ForeignKey(Vehicles, on_delete=models.CASCADE, related_name='accesos')
    evento   = models.ForeignKey(LprEvent, null=True, blank=True,
                                 on_delete=models.SET_NULL, related_name='acceso')
    camera   = models.ForeignKey(CamaraVigilancia, null=True, blank=True,
                                 on_delete=models.SET_NULL, related_name='accesos')
    direccion = models.CharField(max_length=8, choices=Direccion.choices)
    autorizado_por = models.ForeignKey(User, null=True, blank=True,
                                       on_delete=models.SET_NULL, related_name='accesos_autorizados')
    registrado_en = models.DateTimeField(default=timezone.now)
    observacion   = models.CharField(max_length=200, blank=True, default="")

    class Meta:
        ordering = ['-registrado_en']

    def __str__(self):
        return f"{self.vehiculo.placa} {self.direccion} {self.registrado_en:%Y-%m-%d %H:%M}"

