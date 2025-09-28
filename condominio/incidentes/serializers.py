from rest_framework import serializers
from .models import Incidente, ComentarioIncidente

class ComentarioSerializer(serializers.ModelSerializer):
    autor_nombre = serializers.CharField(source='autor.get_full_name', read_only=True)

    class Meta:
        model = ComentarioIncidente
        fields = ['id', 'incidente', 'autor', 'autor_nombre', 'mensaje', 'creado_en']
        read_only_fields = ['id', 'autor', 'creado_en', 'incidente']


class IncidenteCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incidente
        fields = [
            'id', 'titulo', 'descripcion', 'severidad',
            'zona', 'camara', 'lat', 'lng', 'tags', 'imagen'
        ]
        read_only_fields = ['id']

    def create(self, validated_data):
        # set reportado_por desde request en la vista
        return Incidente.objects.create(**validated_data)


class IncidenteReadSerializer(serializers.ModelSerializer):
    comentarios = ComentarioSerializer(many=True, read_only=True)

    class Meta:
        model = Incidente
        fields = [
            'id', 'titulo', 'descripcion', 'severidad', 'estado',
            'reportado_por', 'asignado_a', 'zona', 'camara',
            'lat', 'lng', 'tags', 'imagen',
            'creado_en', 'actualizado', 'resuelto_en', 'cerrado_en',
            'comentarios'
        ]
        read_only_fields = fields
