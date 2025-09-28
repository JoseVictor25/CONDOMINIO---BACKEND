from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
from django.db import models
from django.conf import settings
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db.models import JSONField

User = settings.AUTH_USER_MODEL

class Pago(models.Model):
    class Metodo(models.TextChoices):
        QR            = "qr", "QR"
        TRANSFERENCIA = "transferencia", "Transferencia bancaria"
        DEPOSITO      = "deposito", "Depósito bancario"
        EFECTIVO      = "efectivo", "Efectivo"

    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        APROBADO  = "aprobado", "Aprobado"
        RECHAZADO = "rechazado", "Rechazado"

    # OJO: referencia cruzada a la Factura que vive en la app 'facturacion'
    factura   = models.ForeignKey('facturacion.Factura', on_delete=models.CASCADE, related_name='pagos')
    usuario   = models.ForeignKey(User, on_delete=models.PROTECT, related_name='pagos')

    metodo    = models.CharField(max_length=20, choices=Metodo.choices)
    estado    = models.CharField(max_length=20, choices=Estado.choices, default=Estado.PENDIENTE)

    monto     = models.DecimalField(max_digits=12, decimal_places=2)
    moneda    = models.CharField(max_length=10, default="BOB")

    referencia       = models.CharField(max_length=100, blank=True, default="")
    banco            = models.CharField(max_length=100, blank=True, default="")
    nro_cuenta       = models.CharField(max_length=50,  blank=True, default="")
    qr_datos         = models.TextField(blank=True, default="")
    comprobante_url  = models.URLField(blank=True, default="")

    creado_en  = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-creado_en']

    def __str__(self):
        return f"Pago {self.id} - {self.metodo} - {self.monto} {self.moneda} ({self.estado})"


class Pago(models.Model):
    class Metodo(models.TextChoices):
        QR = "qr", "QR"
        BANCO = "banco", "Transferencia/Depósito"

    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        CONFIRMADO = "confirmado", "Confirmado"
        RECHAZADO = "rechazado", "Rechazado"

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pagos")
    factura = models.ForeignKey("facturacion.Factura", on_delete=models.CASCADE, related_name="pagos")
    metodo = models.CharField(max_length=20, choices=Metodo.choices)
    monto  = models.DecimalField(max_digits=12, decimal_places=2)
    moneda = models.CharField(max_length=10, default="BOB")
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.PENDIENTE)

    fecha  = models.DateTimeField(auto_now_add=True)
    referencia = models.CharField(max_length=100, blank=True, default="")
    comprobante_url = models.URLField(blank=True, default="")
    qr_datos = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-fecha"]
        indexes = [
            models.Index(fields=["usuario", "fecha"]),
            models.Index(fields=["estado"]),
            models.Index(fields=["metodo"]),
        ]


User = settings.AUTH_USER_MODEL


class CategoriaGasto(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField(blank=True, default="")
    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Proveedor(models.Model):
    nombre = models.CharField(max_length=120)
    nit    = models.CharField(max_length=30, blank=True, default="")
    contacto = models.CharField(max_length=120, blank=True, default="")
    telefono = models.CharField(max_length=40, blank=True, default="")
    email    = models.EmailField(blank=True, default="")

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.nit})" if self.nit else self.nombre


class Gasto(models.Model):
    class Estado(models.TextChoices):
        BORRADOR   = "borrador", "Borrador"
        EN_REVISION = "revision", "En revisión"
        APROBADO   = "aprobado", "Aprobado"
        RECHAZADO  = "rechazado", "Rechazado"

    categoria = models.ForeignKey(CategoriaGasto, on_delete=models.PROTECT, related_name="gastos")
    proveedor = models.ForeignKey(Proveedor, null=True, blank=True, on_delete=models.SET_NULL, related_name="gastos")

    descripcion = models.CharField(max_length=200)
    monto  = models.DecimalField(max_digits=12, decimal_places=2,
                                 validators=[MinValueValidator(Decimal("0.01"))])
    moneda = models.CharField(max_length=10, default="BOB")
    fecha  = models.DateField(default=timezone.now)

    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.BORRADOR)
    creado_por   = models.ForeignKey(User, on_delete=models.PROTECT, related_name="gastos_creados")
    aprobado_por = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                                     related_name="gastos_aprobados")
    nota = models.TextField(blank=True, default="")

    comprobante_url = models.URLField(blank=True, default="")

    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-fecha", "-created_at"]
        indexes = [
            models.Index(fields=["fecha"]),
            models.Index(fields=["estado"]),
            models.Index(fields=["categoria", "fecha"]),
        ]

    def __str__(self):
        return f"{self.fecha} - {self.descripcion} ({self.monto} {self.moneda})"


class GastoAuditLog(models.Model):
    """Bitácora de auditoría: quién hizo qué y qué cambió."""
    gasto = models.ForeignKey(Gasto, on_delete=models.CASCADE, related_name="auditoria")
    accion = models.CharField(max_length=20)  # created / updated / status_changed / deleted
    usuario = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)
    timestamp = models.DateTimeField(auto_now_add=True)

    # antes/después como JSON para comparar cambios (solo en update)
    before = JSONField(null=True, blank=True)
    after  = JSONField(null=True, blank=True)
    nota   = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-timestamp"]

