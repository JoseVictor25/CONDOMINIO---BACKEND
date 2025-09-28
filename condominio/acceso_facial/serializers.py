from rest_framework import serializers
from .models import UserFace, AccessTerminal, AccessEvent
from django.contrib.auth import get_user_model

User = get_user_model()

class AccessTerminalSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessTerminal
        fields = ["id", "nombre", "ubicacion", "api_key", "activo", "creado_en"]
        extra_kwargs = {"api_key": {"write_only": True}}

class UserFaceSerializer(serializers.ModelSerializer):
    usuario_username = serializers.ReadOnlyField(source="usuario.username")

    class Meta:
        model = UserFace
        fields = ["id", "usuario", "usuario_username", "embedding", "imagen_referencia", "activo", "creado_en"]
        read_only_fields = ["id", "creado_en"]

class AccessEventSerializer(serializers.ModelSerializer):
    terminal_nombre = serializers.ReadOnlyField(source="terminal.nombre")
    usuario_username = serializers.ReadOnlyField(source="usuario.username")

    class Meta:
        model = AccessEvent
        fields = ["id", "terminal", "terminal_nombre", "usuario", "usuario_username",
                  "metodo", "exito", "score", "snapshot", "detalle", "creado_en"]
        read_only_fields = ["id", "exito", "score", "detalle", "creado_en"]
