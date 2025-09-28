from rest_framework import serializers
from .models import Bitacora

class BitacoraSerializer(serializers.ModelSerializer):
    usuario_username = serializers.CharField(source="usuario.username", read_only=True)

    class Meta:
        model = Bitacora
        fields = [
            "id", "usuario", "usuario_username", "modulo", "accion", "descripcion",
            "metodo_http", "url", "status_code", "ip", "user_agent",
            "objeto_tipo", "objeto_id", "created_at",
        ]
        read_only_fields = ["id", "usuario_username", "created_at"]
