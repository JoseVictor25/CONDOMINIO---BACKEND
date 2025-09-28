from rest_framework import serializers
from .models import ProveedorExterno, ServicioExterno, SolicitudServicio

class ProveedorExternoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProveedorExterno
        fields = "__all__"

class ServicioExternoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServicioExterno
        fields = "__all__"

class SolicitudServicioSerializer(serializers.ModelSerializer):
    solicitante_username = serializers.CharField(source="solicitante.username", read_only=True)
    servicio_nombre = serializers.CharField(source="servicio.nombre", read_only=True)
    proveedor_nombre = serializers.CharField(source="proveedor.nombre", read_only=True)
    asignado_a_username = serializers.CharField(source="asignado_a.username", read_only=True)

    class Meta:
        model = SolicitudServicio
        fields = [
            "id", "solicitante", "solicitante_username",
            "servicio", "servicio_nombre", "descripcion", "ubicacion",
            "fotos_urls", "prioridad", "estado",
            "asignado_a", "asignado_a_username",
            "proveedor", "proveedor_nombre",
            "cita_fecha", "costo_estimado", "costo_final",
            "contacto_nombre", "contacto_telefono",
            "observacion_admin",
            "created_at", "updated_at"
        ]
        read_only_fields = ["id", "created_at", "updated_at", "estado", "solicitante"]
