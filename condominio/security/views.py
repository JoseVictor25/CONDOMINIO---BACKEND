from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from .models import AccesoTag, Visitante
from .serializers import AccesoTagSerializer, VisitanteSerializer

class AccesoTagViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de tags de acceso"""
    queryset = AccesoTag.objects.select_related('usuario', 'unidad_habitacional')
    serializer_class = AccesoTagSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['estado', 'tipo', 'usuario', 'unidad_habitacional']
    search_fields = ['codigo']

class VisitanteViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de visitantes"""
    queryset = Visitante.objects.select_related('unidad_habitacional')
    serializer_class = VisitanteSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['estado', 'unidad_habitacional']
    search_fields = ['nombre', 'ci']
