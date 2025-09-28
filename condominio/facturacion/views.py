# billing/views.py
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Factura, LineaFactura
from .serializers import (
    FacturaListSerializer, FacturaCreateSerializer, FacturaUpdateSerializer,
    LineaFacturaSerializer
)

class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return request.user and request.user.is_staff

class FacturaViewSet(viewsets.ModelViewSet):
    queryset = Factura.objects.select_related("usuario").prefetch_related("items")
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["estado", "periodo", "usuario"]
    search_fields = ["numero", "observacion"]
    ordering_fields = ["fecha_emision", "total"]

    def get_serializer_class(self):
        if self.action == "create":
            return FacturaCreateSerializer
        elif self.action in ("update", "partial_update"):
            return FacturaUpdateSerializer
        return FacturaListSerializer

    @action(detail=True, methods=["post"])
    def marcar_pagada(self, request, pk=None):
        factura = self.get_object()
        if factura.estado == Factura.Estado.ANULADA:
            return Response({"detail": "No se puede pagar una factura anulada."}, status=400)
        factura.estado = Factura.Estado.PAGADA
        factura.pagada_en = timezone.now()
        factura.save(update_fields=["estado", "pagada_en"])
        return Response({"detail": "Factura marcada como pagada."})

    @action(detail=True, methods=["post"])
    def anular(self, request, pk=None):
        factura = self.get_object()
        if factura.estado == Factura.Estado.PAGADA:
            return Response({"detail": "No se puede anular una factura pagada."}, status=400)
        factura.estado = Factura.Estado.ANULADA
        factura.save(update_fields=["estado"])
        return Response({"detail": "Factura anulada."})

    # CRUD simple para líneas (opcional, útil para agregar/quitar ítems luego)
    @action(detail=True, methods=["post"])
    def agregar_item(self, request, pk=None):
        factura = self.get_object()
        ser = LineaFacturaSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        LineaFactura.objects.create(factura=factura, **ser.validated_data)
        factura.recomprobar = factura.recomputar_totales()  # recompute
        factura.save()
        return Response({"detail": "Ítem agregado."}, status=201)

    @action(detail=True, methods=["delete"], url_path="eliminar_item/(?P<item_id>[^/.]+)")
    def eliminar_item(self, request, pk=None, item_id=None):
        factura = self.get_object()
        try:
            item = factura.items.get(pk=item_id)
        except LineaFactura.DoesNotExist:
            return Response({"detail": "Ítem no encontrado."}, status=404)
        item.delete()
        factura.recomputar_totales()
        factura.save()
        return Response({"detail": "Ítem eliminado."})
