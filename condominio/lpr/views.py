from django.shortcuts import render
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import LprEvent, AccessLog, CamaraVigilancia
from .serializers import (
    LprEventIngestSerializer, LprEventReadSerializer,
    AccessLogCreateSerializer, AccessLogReadSerializer,
    CamaraSerializer
)
from vehicles.models import Vehiculo  # ajusta import


class CamaraViewSet(viewsets.ModelViewSet):
    queryset = CamaraVigilancia.objects.all()
    serializer_class = CamaraSerializer
    permission_classes = [permissions.IsAuthenticated]


class LprEventViewSet(viewsets.ReadOnlyModelViewSet):
    """Consulta de eventos; ingestión por acción custom."""
    queryset = LprEvent.objects.select_related('vehiculo', 'camera').all()
    serializer_class = LprEventReadSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['match_status', 'placa', 'camera']
    search_fields = ['placa']

    @action(methods=['post'], detail=False, url_path='ingest')  # POST /api/lpr/events/ingest/
    def ingest(self, request):
        """
        Recibe detecciones OCR/LPR.
        body: { placa, score?, image_b64?, camera_id? }
        """
        s = LprEventIngestSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        data = s.validated_data

        ev = LprEvent(
            placa=data['placa'].upper(),
            score=data.get('score', 0.0),
        )

        camera_id = data.get('camera_id')
        if camera_id:
            ev.camera = get_object_or_404(CamaraVigilancia, pk=camera_id)

        # Vincular a Vehículo si existe
        v = Vehiculo.objects.filter(placa=ev.placa).first()
        if v:
            ev.vehiculo = v
            ev.match_status = LprEvent.MatchStatus.VINCULADO if v.estado == 'activo' else LprEvent.MatchStatus.INACTIVO
        else:
            ev.match_status = LprEvent.MatchStatus.DESCONOCIDO

        ev.save()

        # Adjuntar imagen, si viene en base64
        img_b64 = data.get('image_b64')
        if img_b64:
            ev.attach_image_b64(img_b64)
            ev.save(update_fields=['imagen'])

        return Response(LprEventReadSerializer(ev).data, status=201)


class AccessLogViewSet(viewsets.ModelViewSet):
    queryset = AccessLog.objects.select_related('vehiculo', 'evento', 'camera').all()
    serializer_class = AccessLogReadSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['vehiculo__placa', 'direccion', 'camera']
    search_fields = ['vehiculo__placa', 'observacion']

    def create(self, request, *args, **kwargs):
        """
        Autoriza y registra entrada/salida.
        Si llega evento -> usa ev.vehiculo; si no, busca por placa.
        """
        s = AccessLogCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        data = s.validated_data

        ev = None
        vehiculo = None

        if data.get('evento'):
            ev = get_object_or_404(LprEvent, pk=data['evento'])
            vehiculo = ev.vehiculo or Vehiculo.objects.filter(placa=ev.placa).first()
        else:
            vehiculo = get_object_or_404(Vehiculo, placa=data['placa'].upper())

        if not vehiculo:
            return Response({"detail": "No existe vehículo para registrar."}, status=400)

        camera = ev.camera if ev else None
        log = AccessLog.objects.create(
            vehiculo=vehiculo,
            evento=ev,
            camera=camera,
            direccion=data['direccion'],
            autorizado_por=request.user if request.user.is_authenticated else None,
            observacion=data.get('observacion', "")
        )
        return Response(AccessLogReadSerializer(log).data, status=201)

