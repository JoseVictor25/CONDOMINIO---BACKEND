from rest_framework import serializers
from .models import Visita, Visitante
from django.utils import timezone

class VisitaCreateSerializer(serializers.ModelSerializer):
    """Para que el anfitrión solicite/registre una visita y genere QR."""
    # permitir custom duración/expiración opcional
    duracion_horas = serializers.IntegerField(required=False, min_value=1, max_value=72)

    class Meta:
        model = Visita
        fields = [
            'id',
            'nombre_visitante', 'ci_visitante', 'telefono_visitante',
            'anfitrion', 'unidad_habitacional_id',
            'motivo', 'fecha_programada',
            'duracion_horas',  # virtual
            'token', 'qr_img', 'expira_en', 'estado', 'created_at'
        ]
        read_only_fields = ['id', 'token', 'qr_img', 'expira_en', 'estado', 'created_at']

    def create(self, validated):
        dur = validated.pop('duracion_horas', None)
        visita = Visita.objects.create(**validated)
        if dur:
            visita.expira_en = visita.fecha_programada + timezone.timedelta(hours=dur)
            visita.save(update_fields=['expira_en'])
        return visita


class VisitaReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Visita
        fields = '__all__'


class VisitaValidarSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=64)

    def validate(self, attrs):
        token = attrs['token']
        try:
            visita = Visita.objects.get(token=token)
        except Visita.DoesNotExist:
            raise serializers.ValidationError("Token inválido.")

        now = timezone.now()
        if visita.expira_en < now and visita.estado not in [Visita.Estado.ENTRADA, Visita.Estado.SALIDA]:
            visita.estado = Visita.Estado.EXPIRADA
            visita.save(update_fields=['estado'])
            raise serializers.ValidationError("El QR está expirado.")
        attrs['visita'] = visita
        return attrs
