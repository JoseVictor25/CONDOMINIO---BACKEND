# communication/serializers.py
from rest_framework import serializers
from .models import Mensaje

class MensajeSerializer(serializers.ModelSerializer):
    remitente_username = serializers.CharField(source="remitente.username", read_only=True)
    destinatario_username = serializers.CharField(source="destinatario.username", read_only=True)

    class Meta:
        model = Mensaje
        fields = ["id","remitente","remitente_username","destinatario",
                  "destinatario_username","asunto","cuerpo","leido","created_at"]
        read_only_fields = ["leido","created_at","remitente"]
