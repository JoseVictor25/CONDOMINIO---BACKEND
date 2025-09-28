from django.db import models
from django.conf import settings

class AreaComun(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    ubicacion = models.CharField(max_length=120, blank=True, default='')
    aforo = models.PositiveIntegerField(default=0)
    estado = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nombre']
        db_table = 'areas_comunes_areacomun'  # opcional, pero ayuda a identificar

    def __str__(self):
        return self.nombre


class Reserva(models.Model):
    area = models.ForeignKey(AreaComun, on_delete=models.CASCADE, related_name='reservas')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reservas_areas')
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    motivo = models.CharField(max_length=255, blank=True, default='')
    estado = models.CharField(max_length=20, default='pendiente')  # pendiente|aprobada|rechazada
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_inicio']
        db_table = 'areas_comunes_reserva'
