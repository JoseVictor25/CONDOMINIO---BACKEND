# billing/serializers.py
from rest_framework import serializers
from .models import Factura, LineaFactura
from django.utils import timezone

class LineaFacturaSerializer(serializers.ModelSerializer):
    class Meta:
        model = LineaFactura
        fields = ["id", "descripcion", "cantidad", "precio_unitario"]

class FacturaListSerializer(serializers.ModelSerializer):
    items = LineaFacturaSerializer(many=True, read_only=True)

    class Meta:
        model = Factura
        fields = [
            "id", "numero", "usuario", "periodo",
            "subtotal", "descuentos", "impuestos", "total",
            "estado", "fecha_emision", "fecha_vencimiento",
            "observacion", "nit", "tipo_pago",
            "items", "created_at", "updated_at"
        ]

class FacturaCreateSerializer(serializers.ModelSerializer):
    # creación anidada de items
    items = LineaFacturaSerializer(many=True, write_only=True)

    class Meta:
        model = Factura
        fields = [
            "usuario", "periodo", "fecha_vencimiento",
            "descuentos", "impuestos", "observacion",
            "nit", "tipo_pago",
            "items"
        ]

    def create(self, validated_data):
        items = validated_data.pop("items", [])
        # genera número; cámbialo si tienes folios reales
        ultimo = Factura.objects.order_by("-id").first()
        siguiente = (ultimo.id + 1) if ultimo else 1
        numero = f"F-{timezone.now():%Y%m}{siguiente:05d}"

        factura = Factura.objects.create(
            numero=numero,
            **validated_data
        )
        # crear líneas
        for item in items:
            LineaFactura.objects.create(factura=factura, **item)
        factura.recomputar_totales()
        factura.save()
        return factura

class FacturaUpdateSerializer(serializers.ModelSerializer):
    # actualizar cabecera (no items)
    class Meta:
        model = Factura
        fields = [
            "periodo", "fecha_vencimiento",
            "descuentos", "impuestos", "observacion",
            "nit", "tipo_pago"
        ]
