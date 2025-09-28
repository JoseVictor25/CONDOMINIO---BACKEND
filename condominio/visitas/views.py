from django.shortcuts import render
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Visita
from .serializers import (
    VisitaCreateSerializer, VisitaReadSerializer, VisitaValidarSerializer
)

class IsSecurityOrReadOnly(permissions.BasePermission):
    """
    Permite lectura a autenticados y acciones de validar/registrar a guardias.
    Adapta esta clase a tu sistema de roles si ya tienes 'guardia'.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        # ejemplo trivial: si es superuser o tiene is_staff
        return request.user and request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser)


class VisitaViewSet(viewsets.ModelViewSet):
    queryset = Visita.objects.all().order_by('-created_at')
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['estado', 'anfitrion', 'unidad_habitacional_id']
    search_fields = ['nombre_visitante', 'ci_visitante', 'telefono_visitante', 'motivo']

    def get_serializer_class(self):
        if self.action in ['create']:
            return VisitaCreateSerializer
        return VisitaReadSerializer

    def perform_create(self, serializer):
        # Si quieres fijar anfitrión = usuario autenticado:
        # return serializer.save(anfitrion=self.request.user)
        return serializer.save()

    @action(detail=False, methods=['post'], url_path='validar-qr', permission_classes=[IsSecurityOrReadOnly])
    def validar_qr(self, request):
        """
        Guardia: validar token y marcar ENTRADA si procede.
        Body: { "token": "<...>" }
        """
        ser = VisitaValidarSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        visita = ser.validated_data['visita']

        if visita.estado in [Visita.Estado.ENTRADA, Visita.Estado.SALIDA]:
            return Response({"detail": f"Visita ya marcada como {visita.estado}."}, status=400)

        visita.marcar_entrada()
        visita.save(update_fields=['estado', 'ingreso_en'])
        return Response(VisitaReadSerializer(visita).data, status=200)

    @action(detail=False, methods=['post'], url_path='registrar-salida', permission_classes=[IsSecurityOrReadOnly])
    def registrar_salida(self, request):
        """
        Guardia: registrar salida por token.
        Body: { "token": "<...>" }
        """
        ser = VisitaValidarSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        visita = ser.validated_data['visita']

        if visita.estado != Visita.Estado.ENTRADA:
            return Response({"detail": "La visita no tiene registro de entrada."}, status=400)

        visita.marcar_salida()
        visita.save(update_fields=['estado', 'salida_en'])
        return Response(VisitaReadSerializer(visita).data, status=200)

    @action(detail=True, methods=['post'], url_path='cancelar')
    def cancelar(self, request, pk=None):
        visita = self.get_object()
        if visita.estado in [Visita.Estado.ENTRADA, Visita.Estado.SALIDA]:
            return Response({"detail": "No se puede cancelar una visita con ingreso/salida registrada."}, status=400)
        visita.estado = Visita.Estado.RECHAZADA
        visita.save(update_fields=['estado'])
        return Response(VisitaReadSerializer(visita).data, status=200)

