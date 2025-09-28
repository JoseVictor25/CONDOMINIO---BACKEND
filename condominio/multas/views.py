from django.shortcuts import render
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone

from .models import Multa
from .serializers import MultaSerializer

class IsAdminOrReadOwn(permissions.BasePermission):
    """
    Admin: todo. Usuario normal: sólo lectura de sus multas.
    """
    def has_permission(self, request, view):
        # Todos autenticados pueden entrar al ViewSet
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj: Multa):
        if request.user.is_staff:
            return True
        # Sólo lectura si es el dueño
        if request.method in permissions.SAFE_METHODS:
            return obj.usuario_id == request.user.id
        return False

class MultaViewSet(viewsets.ModelViewSet):
    queryset = Multa.objects.select_related('usuario').all()
    serializer_class = MultaSerializer
    permission_classes = [IsAdminOrReadOwn]

    # Filtros simples por query params
    def get_queryset(self):
        qs = super().get_queryset()
        estado = self.request.query_params.get('estado')
        usuario = self.request.query_params.get('usuario')
        fecha_desde = self.request.query_params.get('desde')
        fecha_hasta = self.request.query_params.get('hasta')

        if not self.request.user.is_staff:
            qs = qs.filter(usuario=self.request.user)
        else:
            if usuario:
                qs = qs.filter(usuario_id=usuario)

        if estado:
            qs = qs.filter(estado=estado)
        if fecha_desde:
            qs = qs.filter(fecha_emision__gte=fecha_desde)
        if fecha_hasta:
            qs = qs.filter(fecha_emision__lte=fecha_hasta)
        return qs

    @action(detail=True, methods=['post'], url_path='pagar')
    def pagar(self, request, pk=None):
        multa = self.get_object()
        if multa.estado == Multa.Estado.PAGADA:
            return Response({"detail": "La multa ya está pagada."}, status=400)
        if multa.estado == Multa.Estado.ANULADA:
            return Response({"detail": "No se puede pagar una multa anulada."}, status=400)

        # Aquí solo marcamos como pagada; CU23 manejará pagos (QR/Banco)
        multa.estado = Multa.Estado.PAGADA
        multa.pagada_en = timezone.now()
        multa.observacion = (multa.observacion or "") + "\nMarcada pagada desde API."
        multa.save(update_fields=['estado', 'pagada_en', 'observacion'])
        return Response(MultaSerializer(multa).data, status=200)

    @action(detail=True, methods=['post'], url_path='anular', permission_classes=[permissions.IsAdminUser])
    def anular(self, request, pk=None):
        multa = self.get_object()
        if multa.estado == Multa.Estado.PAGADA:
            return Response({"detail": "No se puede anular una multa pagada."}, status=400)
        multa.estado = Multa.Estado.ANULADA
        multa.save(update_fields=['estado'])
        return Response(MultaSerializer(multa).data, status=200)

