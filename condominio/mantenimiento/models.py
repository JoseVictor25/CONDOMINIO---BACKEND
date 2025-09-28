from django.db import models
from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal

User = settings.AUTH_USER_MODEL

class TipoMantenimiento(models.Model):
    nombre = models.CharField(max_length=100, unique=True)     # p.ej. “Preventivo”, “Correctivo”, “Inspección”
    descripcion = models.TextField(blank=True, default="")
    def __str__(self): return self.nombre

class OrdenMantenimiento(models.Model):
    class Tipo(models.TextChoices):
        PREVENTIVO = "preventivo", "Preventivo"
        CORRECTIVO = "correctivo", "Correctivo"

    class Prioridad(models.TextChoices):
        BAJA = "baja", "Baja"
        MEDIA = "media", "Media"
        ALTA = "alta", "Alta"
        URGENTE = "urgente", "Urgente"

    class Estado(models.TextChoices):
        ABIERTA     = "abierta", "Abierta"           # creada
        PROGRAMADA  = "programada", "Programada"     # con fecha asignada
        EN_PROGRESO = "en_progreso", "En progreso"   # iniciada
        COMPLETADA  = "completada", "Completada"     # finalizada
        CANCELADA   = "cancelada", "Cancelada"       # anulada

    titulo       = models.CharField(max_length=150)
    descripcion  = models.TextField()

    tipo         = models.CharField(max_length=12, choices=Tipo.choices, default=Tipo.CORRECTIVO)
    prioridad    = models.CharField(max_length=8, choices=Prioridad.choices, default=Prioridad.MEDIA)
    estado       = models.CharField(max_length=12, choices=Estado.choices, default=Estado.ABIERTA)

    # Relacionables (opcionales) — reusa tus apps si existen
    area_id      = models.IntegerField(null=True, blank=True)  # si quieres relacionar con áreas_comunes.AreaComun (guarda el ID)
    area_nombre  = models.CharField(max_length=120, blank=True, default="")  # denormalizado para reportes
    equipo       = models.CharField(max_length=120, blank=True, default="")  # p.ej. “Bomba de agua A”
    
    solicitante  = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="mtto_solicitados")
    responsable  = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="mtto_asignados")

    proveedor    = models.CharField(max_length=120, blank=True, default="")  # si lo ejecuta un externo puntual
    check_list   = models.JSONField(blank=True, default=list)   # ["Revisar fusible", "Ajustar tornillos"]
    adjuntos     = models.JSONField(blank=True, default=list)   # URLs a evidencias

    fecha_programada = models.DateTimeField(null=True, blank=True)
    fecha_inicio     = models.DateTimeField(null=True, blank=True)
    fecha_fin        = models.DateTimeField(null=True, blank=True)

    costo_estimado = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    costo_real     = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    observaciones  = models.TextField(blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["estado", "prioridad"]),
            models.Index(fields=["tipo", "created_at"]),
        ]

    def __str__(self):
        return f"{self.titulo} · {self.get_estado_display()}"

    # pequeñas utilidades
    def programar(self, fecha, responsable=None, costo_estimado=None):
        self.fecha_programada = fecha
        if responsable: self.responsable = responsable
        if costo_estimado is not None: self.costo_estimado = Decimal(str(costo_estimado))
        self.estado = self.Estado.PROGRAMADA

    def iniciar(self, cuando=None):
        self.fecha_inicio = cuando or timezone.now()
        self.estado = self.Estado.EN_PROGRESO

    def completar(self, costo_real=None, cuando=None):
        if costo_real is not None: self.costo_real = Decimal(str(costo_real))
        self.fecha_fin = cuando or timezone.now()
        self.estado = self.Estado.COMPLETADA

    def cancelar(self, motivo=""):
        self.estado = self.Estado.CANCELADA
        if motivo:
            self.observaciones = (self.observaciones + "\nCANCELADA: " + motivo).strip()

