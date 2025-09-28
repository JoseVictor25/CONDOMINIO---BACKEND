from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal

User = settings.AUTH_USER_MODEL

class ProveedorExterno(models.Model):
    nombre = models.CharField(max_length=120)
    rubro  = models.CharField(max_length=80, blank=True, default="")  # electricidad, fontanería, etc.
    telefono = models.CharField(max_length=40, blank=True, default="")
    email    = models.EmailField(blank=True, default="")
    activo   = models.BooleanField(default=True)
    def __str__(self): return self.nombre

class ServicioExterno(models.Model):
    nombre = models.CharField(max_length=120)              # p.ej. "Reparación luminaria", "Fuga de agua"
    categoria = models.CharField(max_length=80, blank=True, default="")  # electricidad/agua/etc.
    descripcion = models.TextField(blank=True, default="")
    def __str__(self): return self.nombre

class SolicitudServicio(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE   = "pendiente",   "Pendiente"
        EN_GESTION  = "en_gestion",  "En gestión"
        PROGRAMADO  = "programado",  "Programado"
        COMPLETADO  = "completado",  "Completado"
        CANCELADO   = "cancelado",   "Cancelado"

    class Prioridad(models.TextChoices):
        BAJA  = "baja",  "Baja"
        MEDIA = "media", "Media"
        ALTA  = "alta",  "Alta"
        URGENTE = "urgente", "Urgente"

    solicitante = models.ForeignKey(User, on_delete=models.CASCADE, related_name="solicitudes_servicio")
    servicio    = models.ForeignKey(ServicioExterno, on_delete=models.PROTECT, related_name="solicitudes")
    descripcion = models.TextField()                        # detalle del problema
    ubicacion   = models.CharField(max_length=200, blank=True, default="") # p.ej. “acera torre A, poste 3”
    fotos_urls  = models.JSONField(blank=True, default=list) # lista de URLs opcional
    prioridad   = models.CharField(max_length=10, choices=Prioridad.choices, default=Prioridad.MEDIA)

    estado      = models.CharField(max_length=15, choices=Estado.choices, default=Estado.PENDIENTE)

    asignado_a  = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                                    related_name="servicios_asignados")  # admin que gestiona
    proveedor   = models.ForeignKey(ProveedorExterno, null=True, blank=True, on_delete=models.SET_NULL)
    cita_fecha  = models.DateTimeField(null=True, blank=True)
    costo_estimado = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    costo_final    = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    contacto_nombre = models.CharField(max_length=120, blank=True, default="")  # contacto del solicitante
    contacto_telefono = models.CharField(max_length=40, blank=True, default="")

    observacion_admin = models.TextField(blank=True, default="") # notas internas admin

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.servicio.nombre} - {self.get_estado_display()} - {self.solicitante}"

