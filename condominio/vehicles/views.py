from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from .models import Vehiculo
from .serializers import VehiculoSerializer

class VehiculoViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de vehículos"""
    queryset = Vehiculo.objects.select_related('unidad_habitacional')
    serializer_class = VehiculoSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['estado', 'unidad_habitacional']
    search_fields = ['placa', 'marca', 'modelo']