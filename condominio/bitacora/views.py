from django.shortcuts import render
from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Bitacora
from .serializers import BitacoraSerializer

class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_staff

class BitacoraViewSet(viewsets.ModelViewSet):
    """
    GET    /api/bitacora/            -> lista con filtros
    POST   /api/bitacora/            -> crear manual (si necesitas)
    """
    queryset = Bitacora.objects.select_related("usuario").all()
    serializer_class = BitacoraSerializer
    permission_classes = [IsAdminOrReadOnly]

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    # filtros exactos
    filterset_fields = {
        "usuario": ["exact"],
        "modulo": ["exact"],
        "metodo_http": ["exact"],
        "status_code": ["exact"],
        "created_at": ["date__gte", "date__lte"],
    }
    # búsqueda por texto
    search_fields = ["accion", "descripcion", "url", "objeto_tipo", "objeto_id", "user_agent", "ip"]
    ordering_fields = ["created_at", "status_code"]
    ordering = ["-created_at"]

    def perform_create(self, serializer):
        # si quieres permitir creación manual desde algún módulo
        ip = self.request.META.get("REMOTE_ADDR")
        ua = self.request.META.get("HTTP_USER_AGENT", "")
        serializer.save(
            usuario=self.request.user if self.request.user.is_authenticated else None,
            metodo_http=self.request.method,
            url=self.request.get_full_path()[:300],
            ip=ip,
            user_agent=ua[:300],
        )

