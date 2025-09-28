from django.shortcuts import render
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Incidente, ComentarioIncidente
from .serializers import (
    IncidenteCreateSerializer, IncidenteReadSerializer, ComentarioSerializer
)
# from .permissions import IsOwnerOrSecurity  # si decides activar permisos más estrictos


class IncidenteViewSet(viewsets.ModelViewSet):
    queryset = Incidente.objects.select_related('reportado_por', 'asignado_a', 'zona', 'camara')
    permission_classes = [permissions.IsAuthenticated]  # o [IsOwnerOrSecurity]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['estado', 'severidad', 'zona', 'camara', 'reportado_por', 'asignado_a']
    search_fields = ['titulo', 'descripcion', 'tags']
    ordering_fields = ['creado_en', 'severidad']

    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return IncidenteCreateSerializer
        return IncidenteReadSerializer

    def perform_create(self, serializer):
        # El autor es el usuario autenticado
        serializer.save(reportado_por=self.request.user)

    @action(detail=True, methods=['post'])
    def asignar(self, request, pk=None):
        inc = self.get_object()
        uid = request.data.get('usuario_id')
        if not uid:
            return Response({"detail": "usuario_id es requerido"}, status=400)
        inc.asignado_a_id = uid
        inc.save(update_fields=['asignado_a'])
        return Response({"detail": "Incidente asignado"}, status=200)

    @action(detail=True, methods=['post'])
    def cambiar_estado(self, request, pk=None):
        inc = self.get_object()
        estado = request.data.get('estado')
        if estado not in dict(Incidente.Estado.choices).keys():
            return Response({"detail": "estado inválido"}, status=400)
        if estado == Incidente.Estado.RESUELTO:
            inc.marcar_resuelto()
        elif estado == Incidente.Estado.CERRADO:
            inc.marcar_cerrado()
        else:
            inc.estado = estado
        inc.save()
        return Response(IncidenteReadSerializer(inc).data, status=200)

    @action(detail=True, methods=['post'])
    def comentar(self, request, pk=None):
        inc = self.get_object()
        msg = request.data.get('mensaje')
        if not msg:
            return Response({"detail": "mensaje es requerido"}, status=400)
        c = ComentarioIncidente.objects.create(
            incidente=inc, autor=request.user, mensaje=msg
        )
        return Response(ComentarioSerializer(c).data, status=201)

