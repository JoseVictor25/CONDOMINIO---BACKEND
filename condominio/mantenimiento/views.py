from django.shortcuts import render
from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils.dateparse import parse_datetime
from .models import TipoMantenimiento, OrdenMantenimiento
from .serializers import TipoMantenimientoSerializer, OrdenMantenimientoSerializer

class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_staff

class TipoMantenimientoViewSet(viewsets.ModelViewSet):
    queryset = TipoMantenimiento.objects.all()
    serializer_class = TipoMantenimientoSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ["nombre", "descripcion"]

class OrdenMantenimientoViewSet(viewsets.ModelViewSet):
    queryset = OrdenMantenimiento.objects.select_related("solicitante", "responsable")
    serializer_class = OrdenMantenimientoSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["estado", "tipo", "prioridad", "responsable", "area_id"]
    search_fields = ["titulo", "descripcion", "equipo", "area_nombre", "proveedor"]
    ordering_fields = ["created_at", "prioridad"]
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = super().get_queryset()
        # No admin: ve las suyas y/o asignadas
        if not self.request.user.is_staff:
            qs = qs.filter(models.Q(solicitante=self.request.user) | models.Q(responsable=self.request.user))
        return qs

    def perform_create(self, serializer):
        # El que crea es el solicitante (puede ser admin, propietario, etc.)
        serializer.save(solicitante=self.request.user)

    # —— Acciones de flujo (solo admin) ——
    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def programar(self, request, pk=None):
        obj = self.get_object()
        fecha = request.data.get("fecha_programada")
        responsable = request.data.get("responsable")
        costo = request.data.get("costo_estimado")

        obj.programar(
            fecha=parse_datetime(fecha) if fecha else None,
            responsable_id=responsable if responsable else None,
            costo_estimado=costo if costo is not None else None
        )
        obj.save()
        return Response(self.get_serializer(obj).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def iniciar(self, request, pk=None):
        obj = self.get_object()
        obj.iniciar()
        obj.save()
        return Response(self.get_serializer(obj).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def completar(self, request, pk=None):
        obj = self.get_object()
        costo = request.data.get("costo_real")
        obj.completar(costo_real=costo)
        obj.save()
        return Response(self.get_serializer(obj).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def cancelar(self, request, pk=None):
        obj = self.get_object()
        motivo = request.data.get("motivo", "")
        obj.cancelar(motivo=motivo)
        obj.save()
        return Response(self.get_serializer(obj).data)

