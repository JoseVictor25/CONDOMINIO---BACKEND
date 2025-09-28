from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import UnidadHabitacional, Propietario, Inquilino, Integrantes, Personal
from .serializers import (
    UnidadHabitacionalSerializer, PropietarioSerializer, InquilinoSerializer,
    IntegrantesSerializer, PersonalSerializer
)

class UnidadHabitacionalViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de unidades habitacionales"""
    queryset = UnidadHabitacional.objects.all()
    serializer_class = UnidadHabitacionalSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['estado', 'bloque']
    search_fields = ['numero', 'bloque']
    ordering_fields = ['numero', 'created_at']

class PropietarioViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de propietarios"""
    queryset = Propietario.objects.select_related('usuario')
    serializer_class = PropietarioSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['estado']
    search_fields = ['usuario__first_name', 'usuario__last_name', 'usuario__email']

class InquilinoViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de inquilinos"""
    queryset = Inquilino.objects.select_related('usuario', 'unidad_habitacional', 'propietario')
    serializer_class = InquilinoSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['estado', 'unidad_habitacional', 'propietario']
    search_fields = ['usuario__first_name', 'usuario__last_name']

class IntegrantesViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de integrantes/familia"""
    queryset = Integrantes.objects.select_related('unidad_habitacional')
    serializer_class = IntegrantesSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['unidad_habitacional', 'relacion']
    search_fields = ['nombre']

class PersonalViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de personal"""
    queryset = Personal.objects.select_related('usuario')
    serializer_class = PersonalSerializer
    filter_backends = [SearchFilter]
    search_fields = ['usuario__first_name', 'usuario__last_name', 'ocupacion']
