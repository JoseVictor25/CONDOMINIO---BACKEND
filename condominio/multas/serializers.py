from rest_framework import serializers
from .models import Multa
from datetime import date

class MultaSerializer(serializers.ModelSerializer):
    usuario_username = serializers.CharField(source='usuario.username', read_only=True)

    class Meta:
        model = Multa
        fields = [
            'id', 'usuario', 'usuario_username',
            'motivo', 'descripcion', 'monto',
            'fecha_emision', 'fecha_vencimiento',
            'estado', 'pagada_en', 'observacion',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'fecha_emision', 'pagada_en', 'created_at', 'updated_at']

    def validate_monto(self, value):
        if value <= 0:
            raise serializers.ValidationError("El monto debe ser mayor a 0.")
        return value

    def validate(self, attrs):
        # Si se envía vencimiento, que no sea anterior a hoy ni a la emisión
        venc = attrs.get('fecha_vencimiento')
        emision = self.instance.fecha_emision if self.instance else date.today()
        if venc and venc < emision:
            raise serializers.ValidationError("La fecha de vencimiento no puede ser anterior a la emisión.")
        return attrs
