from django.db import models
import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone

User = settings.AUTH_USER_MODEL


class Incidente(models.Model):
    class Severidad(models.TextChoices):
        BAJA = "baja", "Baja"
        MEDIA = "media", "Media"
        ALTA  = "alta",  "Alta"

    class Estado(models.TextChoices):
        NUEVO      = "nuevo",      "Nuevo"
        EN_PROCESO = "en_proceso", "En proceso"
        RESUELTO   = "resuelto",   "Resuelto"
        CERRADO    = "cerrado",    "Cerrado"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    titulo = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True, default="")
    severidad = models.CharField(max_length=10, choices=Severidad.choices, default=Severidad.BAJA)
    estado = models.CharField(max_length=12, choices=Estado.choices, default=Estado.NUEVO)

    reportado_por = models.ForeignKey(User, on_delete=models.CASCADE, related_name="incidentes_reportados")
    asignado_a    = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="incidente_asignado")

    zona   = models.ForeignKey('seguridad.Zona', null=True, blank=True, on_delete=models.SET_NULL, related_name='incidentes')
    camara = models.ForeignKey('seguridad.CamaraVigilancia', null=True, blank=True, on_delete=models.SET_NULL, related_name='incidente')

    imagen = models.ImageField(upload_to='incidentes/', null=True, blank=True)

    lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)   # -90..90
    lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)   # -180..180

    tags = models.JSONField(default=list, blank=True)  # p.ej. ["ruido","perro_suelto"]

    creado_en   = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)
    resuelto_en = models.DateTimeField(null=True, blank=True)
    cerrado_en  = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-creado_en']

    def __str__(self):
        return f"[{self.severidad}] {self.titulo}"

    def marcar_resuelto(self):
        self.estado = self.Estado.RESUELTO
        self.resuelto_en = timezone.now()

    def marcar_cerrado(self):
        self.estado = self.Estado.CERRADO
        self.cerrado_en = timezone.now()


class ComentarioIncidente(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    incidente = models.ForeignKey(Incidente, on_delete=models.CASCADE, related_name='comentarios')
    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comentarios_incidente')
    mensaje = models.TextField()
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['creado_en']

