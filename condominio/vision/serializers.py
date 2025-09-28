from rest_framework import serializers
from .models import Camera, CameraEvent, Incident, Zone

class ZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Zone
        fields = "__all__"

class CameraSerializer(serializers.ModelSerializer):
    zona_nombre = serializers.ReadOnlyField(source="zona.nombre", default=None)
    class Meta:
        model = Camera
        fields = ["id","nombre","ubicacion","zona","zona_nombre","api_key","activa","created_at"]
        extra_kwargs = {"api_key": {"write_only": True}}

class CameraEventSerializer(serializers.ModelSerializer):
    camara_nombre = serializers.ReadOnlyField(source="camara.nombre")
    zona = serializers.ReadOnlyField(source="camara.zona.nombre")
    class Meta:
        model = CameraEvent
        fields = ["id","camara","camara_nombre","zona","label","score","occurred_at","snapshot","meta","created_at"]

class IncidentSerializer(serializers.ModelSerializer):
    camara_nombre = serializers.ReadOnlyField(source="camara.nombre", default=None)
    zona_nombre = serializers.ReadOnlyField(source="zona.nombre", default=None)
    relacionados = CameraEventSerializer(many=True, read_only=True)
    class Meta:
        model = Incident
        fields = ["id","zona","zona_nombre","camara","camara_nombre","label","titulo","descripcion",
                  "prioridad","score","estado","relacionados","asignado_a","creado_por","created_at","updated_at"]
        read_only_fields = ["created_at","updated_at","creado_por","relacionados","score"]
