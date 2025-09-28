from rest_framework import serializers
from .models import AreaComun, Reserva

class AreaComunSerializer(serializers.ModelSerializer):
    class Meta:
        model = AreaComun
        fields = ['id', 'nombre', 'ubicacion', 'aforo', 'estado', 'created_at']
        read_only_fields = ['id', 'created_at']


class ReservaSerializer(serializers.ModelSerializer):
    usuario = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Reserva
        fields = ['id', 'area', 'usuario', 'fecha_inicio', 'fecha_fin', 'motivo', 'estado', 'created_at']
        read_only_fields = ['id', 'estado', 'created_at']

    def validate(self, attrs):
        fi = attrs.get('fecha_inicio')
        ff = attrs.get('fecha_fin')
        if fi and ff and ff <= fi:
            raise serializers.ValidationError("fecha_fin debe ser posterior a fecha_inicio")

        area = attrs.get('area')
        # validación de traslape simple
        if area and fi and ff:
            qs = (Reserva.objects
                        .filter(area=area, estado__in=['pendiente','aprobada'])
                        .filter(fecha_inicio__lt=ff, fecha_fin__gt=fi))
            # si estamos editando, excluir la misma
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError("El horario solicitado se traslapa con otra reserva.")
        return attrs
