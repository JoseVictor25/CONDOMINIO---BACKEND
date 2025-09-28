from django.shortcuts import render
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Notification
from .serializers import NotificationSerializer

class IsAdminOrReadOwn(permissions.BasePermission):
    """
    Admin puede todo. Usuario normal solo ve sus notificaciones
    (y broadcast: destinatario==None). No puede crear/editar/borrar.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_staff

    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        # solo si es suya o broadcast
        return (obj.destinatario == request.user) or (obj.destinatario is None)

class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.select_related('destinatario', 'creada_por').all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAdminOrReadOwn]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['leida', 'tipo', 'prioridad']
    search_fields = ['titulo', 'cuerpo']
    ordering_fields = ['created_at', 'prioridad']

    def get_queryset(self):
        qs = super().get_queryset().order_by('-created_at')
        user = self.request.user
        # Admin puede ver todo (y además ?all=1 por si quieres usarlo)
        if user.is_staff and self.request.query_params.get('all'):
            return qs
        # Usuarios normales: lo propio + broadcast
        return qs.filter(models.Q(destinatario=user) | models.Q(destinatario__isnull=True))

    @action(detail=True, methods=['patch'], url_path='marcar-leida')
    def marcar_leida(self, request, pk=None):
        notif = self.get_object()
        # si no es admin, debe ser destinatario o broadcast (broadcast la puede marcar cualquiera)
        if not request.user.is_staff and (notif.destinatario and notif.destinatario != request.user):
            return Response({"detail": "No permitido"}, status=403)
        notif.leida = True
        notif.save(update_fields=['leida'])
        return Response({"detail": "OK", "leida": True})

    @action(detail=False, methods=['post'], url_path='broadcast')
    def crear_broadcast(self, request):
        """
        Crea una notificación para todos (destinatario=null).
        Solo admin.
        """
        if not request.user.is_staff:
            return Response({"detail": "Solo admin"}, status=403)
        data = request.data.copy()
        data['destinatario'] = None
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        notif = serializer.save()
        return Response(self.get_serializer(notif).data, status=201)

