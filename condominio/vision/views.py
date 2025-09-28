from django.shortcuts import render
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.core.files.base import ContentFile
from base64 import b64decode
from .models import Camera, CameraEvent, Incident, Zone
from .serializers import CameraSerializer, CameraEventSerializer, IncidentSerializer, ZoneSerializer
from .engine import handle_camera_event

class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_staff)

def get_camera_from_request(request):
    key = request.headers.get("X-Camera-Key")
    if not key:
        return None
    try:
        return Camera.objects.get(api_key=key, activa=True)
    except Camera.DoesNotExist:
        return None

class ZoneViewSet(viewsets.ModelViewSet):
    queryset = Zone.objects.all()
    serializer_class = ZoneSerializer
    permission_classes = [IsAdmin]

class CameraViewSet(viewsets.ModelViewSet):
    queryset = Camera.objects.select_related("zona").all()
    serializer_class = CameraSerializer
    permission_classes = [IsAdmin]

class CameraEventViewSet(viewsets.ModelViewSet):
    """
    Ingesta de detecciones (desde cámaras/microservicio).
    Permite enviar imagen en base64 o sólo metadatos.
    """
    queryset = CameraEvent.objects.select_related("camara","camara__zona").all()
    serializer_class = CameraEventSerializer
    permission_classes = [permissions.AllowAny]  # ingesta por clave de cámara

    def create(self, request, *args, **kwargs):
        cam = get_camera_from_request(request)
        if not cam:
            return Response({"detail": "Cámara no autorizada"}, status=401)

        data = request.data.copy()
        data["camara"] = str(cam.id)

        # snapshot opcional en base64
        img_b64 = data.pop("image_b64", None)
        snapshot = None
        if img_b64:
            if isinstance(img_b64, list):
                img_b64 = img_b64[0]
            if "," in img_b64:
                img_b64 = img_b64.split(",", 1)[1]
            raw = b64decode(img_b64)
            snapshot = ContentFile(raw)

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        evt = serializer.save()

        if snapshot:
            evt.snapshot.save(f"{evt.id}.jpg", snapshot, save=True)

        # disparar lógica de incidentes
        inc = handle_camera_event(evt, user=request.user if request.user.is_authenticated else None)
        headers = self.get_success_headers(serializer.data)
        resp = self.get_serializer(evt).data
        resp["incident_id"] = str(inc.id) if inc else None
        return Response(resp, status=status.HTTP_201_CREATED, headers=headers)

class IncidentViewSet(viewsets.ModelViewSet):
    queryset = Incident.objects.select_related("zona","camara").prefetch_related("relacionados").all()
    serializer_class = IncidentSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=["post"])
    def abrir(self, request, pk=None):
        inc = self.get_object()
        inc.estado = Incident.Estado.ABIERTO
        inc.save(update_fields=["estado"])
        return Response(IncidentSerializer(inc).data)

    @action(detail=True, methods=["post"])
    def resolver(self, request, pk=None):
        inc = self.get_object()
        inc.estado = Incident.Estado.RESUELTO
        inc.save(update_fields=["estado"])
        return Response(IncidentSerializer(inc).data)
