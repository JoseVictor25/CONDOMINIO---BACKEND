# communication/views.py
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Mensaje
from .serializers import MensajeSerializer

class IsSenderOrRecipient(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        u = request.user
        return u.is_authenticated and (obj.remitente_id == u.id or obj.destinatario_id == u.id)

class MensajeViewSet(viewsets.ModelViewSet):
    queryset = Mensaje.objects.select_related("remitente", "destinatario")
    serializer_class = MensajeSerializer
    permission_classes = [permissions.IsAuthenticated, IsSenderOrRecipient]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        tipo = self.request.query_params.get("tipo", "inbox")
        qs = qs.filter(remitente=user) if tipo == "sent" else qs.filter(destinatario=user)
        leido = self.request.query_params.get("leido")
        if leido in ("true", "false"):
            qs = qs.filter(leido=(leido == "true"))
        return qs

    def perform_create(self, serializer):
        serializer.save(remitente=self.request.user, leido=False)

    @action(detail=True, methods=["patch"], url_path="marcar-leido")
    def marcar_leido(self, request, pk=None):
        mensaje = self.get_object()
        if mensaje.destinatario_id != request.user.id:
            return Response({"detail": "Solo el destinatario puede marcar como leído."},
                            status=status.HTTP_403_FORBIDDEN)
        mensaje.leido = True
        mensaje.save(update_fields=["leido"])
        return Response({"detail": "OK", "id": mensaje.id, "leido": True})
