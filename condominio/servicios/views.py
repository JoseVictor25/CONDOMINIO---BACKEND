from django.shortcuts import render
from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import ProveedorExterno, ServicioExterno, SolicitudServicio
from .serializers import ProveedorExternoSerializer, ServicioExternoSerializer, SolicitudServicioSerializer

class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:  # GET/HEAD/OPTIONS
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_staff

class IsOwnerOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or obj.solicitante_id == request.user.id

class ProveedorExternoViewSet(viewsets.ModelViewSet):
    queryset = ProveedorExterno.objects.all()
    serializer_class = ProveedorExternoSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ["nombre", "rubro", "telefono", "email"]

class ServicioExternoViewSet(viewsets.ModelViewSet):
    queryset = ServicioExterno.objects.all()
    serializer_class = ServicioExternoSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ["nombre", "categoria", "descripcion"]

class SolicitudServicioViewSet(viewsets.ModelViewSet):
    queryset = SolicitudServicio.objects.select_related("solicitante", "servicio", "proveedor", "asignado_a")
    serializer_class = SolicitudServicioSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["estado", "prioridad", "servicio", "proveedor", "asignado_a"]
    search_fields = ["descripcion", "ubicacion", "contacto_nombre", "contacto_telefono"]
    ordering_fields = ["created_at", "prioridad"]
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = super().get_queryset()
        # los no-admin solo ven sus solicitudes
        if not self.request.user.is_staff:
            qs = qs.filter(solicitante=self.request.user)
        return qs

    def perform_create(self, serializer):
        serializer.save(solicitante=self.request.user, estado=SolicitudServicio.Estado.PENDIENTE)

    def get_permissions(self):
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsOwnerOrAdmin()]
        return super().get_permissions()

    # —— Acciones del flujo (solo Admin) ——
    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def asignar(self, request, pk=None):
        obj = self.get_object()
        obj.asignado_a_id = request.data.get("asignado_a") or request.user.id
        obj.estado = SolicitudServicio.Estado.EN_GESTION
        obj.save(update_fields=["asignado_a", "estado", "updated_at"])
        return Response(self.get_serializer(obj).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def programar(self, request, pk=None):
        obj = self.get_object()
        obj.proveedor_id = request.data.get("proveedor")
        obj.cita_fecha = request.data.get("cita_fecha")
        obj.costo_estimado = request.data.get("costo_estimado")
        obj.estado = SolicitudServicio.Estado.PROGRAMADO
        obj.save(update_fields=["proveedor", "cita_fecha", "costo_estimado", "estado", "updated_at"])
        return Response(self.get_serializer(obj).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def completar(self, request, pk=None):
        obj = self.get_object()
        obj.costo_final = request.data.get("costo_final")
        obj.estado = SolicitudServicio.Estado.COMPLETADO
        obj.save(update_fields=["costo_final", "estado", "updated_at"])
        return Response(self.get_serializer(obj).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def cancelar(self, request, pk=None):
        obj = self.get_object()
        obj.estado = SolicitudServicio.Estado.CANCELADO
        obj.observacion_admin = request.data.get("observacion_admin", "")
        obj.save(update_fields=["estado", "observacion_admin", "updated_at"])
        return Response(self.get_serializer(obj).data)

