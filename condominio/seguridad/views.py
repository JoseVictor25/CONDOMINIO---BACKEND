from django.shortcuts import render
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import SensorEvent, AnomalyRule, AnomalyEvent
from .serializers import SensorEventSerializer, AnomalyRuleSerializer, AnomalyEventSerializer
from .detector import detect_by_rules_for_event
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Zona, CamaraVigilancia
from .serializers import ZonaSerializer, CamaraVigilanciaSerializer

class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_staff)

class SensorEventViewSet(viewsets.ModelViewSet):
    """
    Ingesta de telemetría + trigger de detección por evento.
    """
    queryset = SensorEvent.objects.all().order_by("-occurred_at")
    serializer_class = SensorEventSerializer
    permission_classes = [permissions.IsAuthenticated]  # ajústalo según tu arquitectura

    def perform_create(self, serializer):
        event = serializer.save()
        detect_by_rules_for_event(event)

class AnomalyRuleViewSet(viewsets.ModelViewSet):
    queryset = AnomalyRule.objects.all().order_by("-created_at")
    serializer_class = AnomalyRuleSerializer
    permission_classes = [IsAdmin]

class AnomalyEventViewSet(viewsets.ModelViewSet):
    queryset = AnomalyEvent.objects.select_related("rule").prefetch_related("related_events").all()
    serializer_class = AnomalyEventSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=["post"])
    def acknowledge(self, request, pk=None):
        ae = self.get_object()
        ae.estado = AnomalyEvent.Estado.ACK
        ae.acknowledged_by = request.user
        ae.save(update_fields=["estado","acknowledged_by"])
        return Response(AnomalyEventSerializer(ae).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        ae = self.get_object()
        ae.estado = AnomalyEvent.Estado.RES
        ae.resolved_by = request.user
        ae.resolved_at = timezone.now()
        ae.save(update_fields=["estado","resolved_by","resolved_at"])
        return Response(AnomalyEventSerializer(ae).data)
    


class IsSecurityOrAdmin(permissions.BasePermission):
    """
    Permite acciones a admin o a usuarios con rol 'seguridad' (ajústalo a tu lógica real).
    Si no gestionas roles aún, puedes dejar IsAuthenticated.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        # ejemplo: si guardas el rol en request.user.rol.nombre
        rol = getattr(getattr(request.user, "rolusuario", None), "rol", None)
        return getattr(rol, "nombre", "").lower() in {"seguridad", "admin"}


class ZonaViewSet(viewsets.ModelViewSet):
    queryset = Zona.objects.all()
    serializer_class = ZonaSerializer
    permission_classes = [permissions.IsAuthenticated]  # o [IsSecurityOrAdmin]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["estado"]
    search_fields = ["nombre", "ubicacion", "descripcion"]
    ordering_fields = ["nombre", "created_at"]


class CamaraVigilanciaViewSet(viewsets.ModelViewSet):
    queryset = CamaraVigilancia.objects.select_related("zona")
    serializer_class = CamaraVigilanciaSerializer
    permission_classes = [permissions.IsAuthenticated]  # o [IsSecurityOrAdmin]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["tipo", "activa", "health_status", "zona"]
    search_fields = ["nombre", "ip", "rtsp_url"]
    ordering_fields = ["created_at", "nombre"]

    @action(detail=True, methods=["get"])
    def health(self, request, pk=None):
        cam = self.get_object()
        # Aquí harías un ping/RTSP real; devolvemos estado guardado
        return Response(
            {
                "id": str(cam.id),
                "nombre": cam.nombre,
                "health_status": cam.health_status,
                "ultima_revision": cam.ultima_revision,
                "activa": cam.activa,
            },
            status=200,
        )

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        cam = self.get_object()
        cam.activa = not cam.activa
        cam.ultima_revision = timezone.now()
        cam.save(update_fields=["activa", "ultima_revision"])
        return Response({"id": str(cam.id), "activa": cam.activa}, status=200)

    @action(detail=True, methods=["post"])
    def assign_zone(self, request, pk=None):
        cam = self.get_object()
        zona_id = request.data.get("zona_id")
        if not zona_id:
            return Response({"detail": "zona_id es requerido"}, status=400)
        try:
            zona = Zona.objects.get(pk=zona_id)
        except Zona.DoesNotExist:
            return Response({"detail": "Zona no existe"}, status=404)
        cam.zona = zona
        cam.save(update_fields=["zona"])
        return Response({"id": str(cam.id), "zona": str(zona.id)}, status=200)


