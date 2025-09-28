from rest_framework import serializers
from .models import LprEvent, AccessLog, CamaraVigilancia
from vehicles.models import Vehiculo   # ajusta import

class CamaraSerializer(serializers.ModelSerializer):
    class Meta:
        model = CamaraVigilancia
        fields = '__all__'


class LprEventIngestSerializer(serializers.Serializer):
    """
    Payload de la cámara/servicio OCR.
    """
    placa = serializers.CharField(max_length=16)
    score = serializers.FloatField(required=False, default=0.0)
    image_b64 = serializers.CharField(required=False, allow_blank=True)  # data URL base64
    camera_id = serializers.UUIDField(required=False)
    meta = serializers.DictField(required=False)


class LprEventReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = LprEvent
        fields = '__all__'


class AccessLogCreateSerializer(serializers.Serializer):
    """
    Autorizar/registrar entrada o salida.
    """
    evento = serializers.UUIDField(required=False)
    placa  = serializers.CharField(required=False, max_length=16)
    direccion = serializers.ChoiceField(choices=AccessLog.Direccion.choices)
    observacion = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        if not data.get('evento') and not data.get('placa'):
            raise serializers.ValidationError("Debes enviar 'evento' o 'placa'.")
        return data


class AccessLogReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessLog
        fields = '__all__'
