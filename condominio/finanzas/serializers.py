from rest_framework import serializers
from decimal import Decimal
from django.utils import timezone
from facturacion.models import Factura
from .models import Pago
from rest_framework import serializers
from .models import CategoriaGasto, Proveedor, Gasto, GastoAuditLog

class PagoCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pago
        fields = [
            "id", "factura", "usuario", "metodo", "monto", "moneda",
            "referencia", "banco", "nro_cuenta", "qr_datos", "comprobante_url",
            "estado", "creado_en"
        ]
        read_only_fields = ["id", "estado", "creado_en"]

    def validate(self, data):
        factura: Factura = data["factura"]
        monto = Decimal(data["monto"])

        if factura.estado == Factura.Estado.PAGADA:
            raise serializers.ValidationError("La factura ya está pagada.")
        if factura.estado == Factura.Estado.ANULADA:
            raise serializers.ValidationError("La factura está anulada.")

        if monto != factura.total:
            raise serializers.ValidationError(
                f"El monto ({monto}) debe coincidir con el total de la factura ({factura.total})."
            )
        return data

    def create(self, validated_data):
        pago: Pago = Pago.objects.create(**validated_data)
        # Política: aprobar automáticamente y marcar factura como pagada
        pago.estado = Pago.Estado.APROBADO
        pago.save()

        factura: Factura = pago.factura
        factura.estado = Factura.Estado.PAGADA
        factura.pagada_en = timezone.now()
        factura.save(update_fields=["estado", "pagada_en"])
        return pago


class PagoReadSerializer(serializers.ModelSerializer):
    factura_numero = serializers.CharField(source="factura.numero", read_only=True)
    usuario_username = serializers.CharField(source="usuario.username", read_only=True)

    class Meta:
        model = Pago
        fields = [
            "id", "factura", "factura_numero", "usuario", "usuario_username",
            "metodo", "estado", "monto", "moneda", "referencia",
            "banco", "nro_cuenta", "qr_datos", "comprobante_url",
            "creado_en"
        ]


class PagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pago
        fields = "__all__"
        read_only_fields = ("id", "fecha")

class PagoListSerializer(serializers.ModelSerializer):
    usuario_nombre = serializers.CharField(source="usuario.username", read_only=True)
    factura_numero = serializers.CharField(source="factura.numero", read_only=True)

    class Meta:
        model = Pago
        fields = ("id", "fecha", "usuario", "usuario_nombre", "factura", "factura_numero",
                  "metodo", "estado", "monto", "moneda", "referencia")

class CategoriaGastoSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaGasto
        fields = "__all__"

class ProveedorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Proveedor
        fields = "__all__"

class GastoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source="categoria.nombre", read_only=True)
    proveedor_nombre = serializers.CharField(source="proveedor.nombre", read_only=True)
    creado_por_nombre = serializers.CharField(source="creado_por.username", read_only=True)
    aprobado_por_nombre = serializers.CharField(source="aprobado_por.username", read_only=True)

    class Meta:
        model = Gasto
        fields = (
            "id", "categoria", "categoria_nombre", "proveedor", "proveedor_nombre",
            "descripcion", "monto", "moneda", "fecha",
            "estado", "nota", "comprobante_url",
            "creado_por", "creado_por_nombre", "aprobado_por", "aprobado_por_nombre",
            "created_at", "updated_at",
        )
        read_only_fields = ("creado_por", "aprobado_por", "estado")

    def create(self, validated_data):
        validated_data["creado_por"] = self.context["request"].user
        gasto = super().create(validated_data)
        GastoAuditLog.objects.create(gasto=gasto, accion="created", usuario=self.context["request"].user)
        return gasto

    def update(self, instance, validated_data):
        before = GastoSerializer(instance).data
        gasto = super().update(instance, validated_data)
        after = GastoSerializer(gasto).data
        GastoAuditLog.objects.create(
            gasto=gasto, accion="updated",
            usuario=self.context["request"].user,
            before=before, after=after
        )
        return gasto


class GastoAuditSerializer(serializers.ModelSerializer):
    usuario_nombre = serializers.CharField(source="usuario.username", read_only=True)
    class Meta:
        model = GastoAuditLog
        fields = ("id", "gasto", "accion", "usuario", "usuario_nombre", "timestamp", "before", "after", "nota")

