from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Reporte(models.Model):
    class Tipo(models.TextChoices):
        INGRESOS   = "ingresos",   "Ingresos (Pagos)"
        GASTOS     = "gastos",     "Gastos"
        BALANCE    = "balance",    "Balance (Ingresos - Gastos)"
        MOROSIDAD  = "morosidad",  "Morosidad"
        USO_AREAS  = "uso_areas",  "Uso de áreas comunes"

    tipo         = models.CharField(max_length=20, choices=Tipo.choices)
    params       = models.JSONField(default=dict, blank=True)
    solicitado_por = models.ForeignKey(User, null=True, blank=True,
                                       on_delete=models.SET_NULL, related_name="reportes_solicitados")
    generado_en  = models.DateTimeField(auto_now_add=True)
    formato      = models.CharField(max_length=10, default="json")  # json | csv | pdf
    archivo      = models.FileField(upload_to="reportes/", null=True, blank=True)

    # caché del resultado JSON (primeras páginas o resumen)
    resumen_json = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-generado_en"]

    def __str__(self):
        return f"{self.get_tipo_display()} {self.generado_en:%Y-%m-%d %H:%M}"

