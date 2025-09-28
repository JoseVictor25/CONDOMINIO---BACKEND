from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Bitacora(models.Model):
    class Modulo(models.TextChoices):
        AUTH = "auth", "Autenticación"
        USERS = "users", "Usuarios"
        ROLES = "roles", "Roles"
        PERMISOS = "permisos", "Permisos"
        COMUNICACION = "comunicacion", "Comunicación"
        NOTIFICACIONES = "notificaciones", "Notificaciones"
        AREAS = "areas", "Áreas comunes"
        RESERVAS = "reservas", "Reservas"
        MULTAS = "multas", "Multas"
        FACTURAS = "facturas", "Facturas"
        PAGOS = "pagos", "Pagos"
        FINANZAS = "finanzas", "Finanzas"
        OTROS = "otros", "Otros"

    usuario      = models.ForeignKey(User, null=True, blank=True,
                                     on_delete=models.SET_NULL, related_name="eventos_bitacora")
    modulo       = models.CharField(max_length=30, choices=Modulo.choices, default=Modulo.OTROS)
    accion       = models.CharField(max_length=100)                 # p.ej. "crear", "actualizar", "eliminar", "login"
    descripcion  = models.TextField(blank=True, default="")         # texto libre
    metodo_http  = models.CharField(max_length=10, blank=True, default="")
    url          = models.CharField(max_length=300, blank=True, default="")
    status_code  = models.PositiveIntegerField(null=True, blank=True)

    ip           = models.GenericIPAddressField(null=True, blank=True)
    user_agent   = models.CharField(max_length=300, blank=True, default="")

    objeto_tipo  = models.CharField(max_length=50, blank=True, default="")  # p.ej. "factura"
    objeto_id    = models.CharField(max_length=50, blank=True, default="")  # p.ej. "123"

    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes  = [
            models.Index(fields=["modulo", "created_at"]),
            models.Index(fields=["usuario", "created_at"]),
        ]

    def __str__(self):
        u = self.usuario_id or "anon"
        return f"[{self.created_at:%Y-%m-%d %H:%M}] {self.modulo} - {self.accion} ({u})"

