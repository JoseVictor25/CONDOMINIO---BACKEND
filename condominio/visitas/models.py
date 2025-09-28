from django.db import models
import uuid, qrcode, io, os
from datetime import timedelta
from django.db import models
from django.conf import settings
from django.core.files.base import ContentFile
from django.utils import timezone

User = settings.AUTH_USER_MODEL

class Visitante(models.Model):
    """Catálogo (opcional) de visitantes frecuentes."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=120)
    ci = models.CharField(max_length=40, blank=True)
    telefono = models.CharField(max_length=40, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


class Visita(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        APROBADA  = "aprobada",  "Aprobada"
        RECHAZADA = "rechazada", "Rechazada"
        EXPIRADA  = "expirada",  "Expirada"
        ENTRADA   = "entrada",   "Con ingreso"
        SALIDA    = "salida",    "Con salida"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Datos del visitante (sin obligarte a tener Visitante)
    nombre_visitante  = models.CharField(max_length=120)
    ci_visitante      = models.CharField(max_length=40, blank=True)
    telefono_visitante= models.CharField(max_length=40, blank=True)

    anfitrion = models.ForeignKey(User, on_delete=models.CASCADE, related_name='visitas_solicitadas')
    unidad_habitacional_id = models.UUIDField()  # id de tu UnidadHabitacional

    motivo = models.CharField(max_length=200, blank=True)
    fecha_programada = models.DateTimeField(default=timezone.now)

    # Token + QR
    token   = models.CharField(max_length=64, unique=True, db_index=True)
    qr_img  = models.ImageField(upload_to='visitas/qr/', blank=True, null=True)
    expira_en = models.DateTimeField()

    # Auditoría de acceso
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PENDIENTE)
    ingreso_en = models.DateTimeField(blank=True, null=True)
    salida_en  = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre_visitante} → UH {self.unidad_habitacional_id} ({self.estado})"

    @staticmethod
    def _nuevo_token():
        return uuid.uuid4().hex  # 32 chars

    def generar_qr(self):
        """Genera QR con el token y lo guarda en qr_img."""
        data = {"token": self.token}
        img = qrcode.make(data)
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        filename = f"qr_{self.token}.png"
        self.qr_img.save(filename, ContentFile(buf.getvalue()), save=False)

    def marcar_entrada(self):
        self.estado = self.Estado.ENTRADA
        self.ingreso_en = timezone.now()

    def marcar_salida(self):
        self.estado = self.Estado.SALIDA
        self.salida_en = timezone.now()

    def save(self, *args, **kwargs):
        creating = self._state.adding
        if creating:
            self.token = self._nuevo_token()
            # Validez por defecto: 24h desde la fecha_programada
            self.expira_en = (self.fecha_programada + timedelta(hours=24))
        super().save(*args, **kwargs)
        if creating and not self.qr_img:
            self.generar_qr()
            super().save(update_fields=['qr_img'])
