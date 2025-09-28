# billing/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal

User = settings.AUTH_USER_MODEL

class Factura(models.Model):
    class Estado(models.TextChoices):
        EMITIDA  = "emitida",  "Emitida"
        PAGADA   = "pagada",   "Pagada"
        VENCIDA  = "vencida",  "Vencida"
        ANULADA  = "anulada",  "Anulada"

    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="facturas")
    numero  = models.CharField(max_length=30, unique=True)
    periodo = models.CharField(max_length=7, help_text="AAAA-MM, ej. 2025-09")

    # opcionales (para empatar con tu diagrama)
    nit = models.CharField(max_length=20, blank=True, default="")
    tipo_pago = models.CharField(
        max_length=20,
        blank=True,
        default="",
        help_text="p.ej. qr, banco, efectivo, tarjeta"
    )

    subtotal   = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    descuentos = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    impuestos  = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total      = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.EMITIDA)

    fecha_emision      = models.DateField(default=timezone.now)
    fecha_vencimiento  = models.DateField(null=True, blank=True)
    pagada_en          = models.DateTimeField(null=True, blank=True)

    observacion = models.TextField(blank=True, default="")  # glosa global
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Factura {self.numero} - {self.usuario}"

    def recomputar_totales(self):
        subtotal = sum((li.cantidad * li.precio_unitario) for li in self.items.all())
        self.subtotal = subtotal
        if self.descuentos is None:
            self.descuentos = Decimal("0.00")
        if self.impuestos is None:
            self.impuestos = Decimal("0.00")
        self.total = subtotal - self.descuentos + self.impuestos


class LineaFactura(models.Model):
    factura = models.ForeignKey(Factura, on_delete=models.CASCADE, related_name="items")
    descripcion = models.CharField(max_length=200)  # concepto del ítem
    cantidad = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("1.00"))
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.descripcion} ({self.cantidad} x {self.precio_unitario})"
