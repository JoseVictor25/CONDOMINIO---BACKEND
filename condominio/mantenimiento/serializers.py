from rest_framework import serializers
from .models import TipoMantenimiento, OrdenMantenimiento

class TipoMantenimientoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoMantenimiento
        fields = "__all__"

class OrdenMantenimientoSerializer(serializers.ModelSerializer):
    solicitante_username = serializers.CharField(source="solicitante.username", read_only=True)
    responsable_username = serializers.CharField(source="responsable.username", read_only=True)

    class Meta:
        model = OrdenMantenimiento
        fields = [
            "id", "titulo", "descripcion", "tipo", "prioridad", "estado",
            "area_id", "area_nombre", "equipo",
            "solicitante", "solicitante_username",
            "responsable", "responsable_username",
            "proveedor", "check_list", "adjuntos",
            "fecha_programada", "fecha_inicio", "fecha_fin",
            "costo_estimado", "costo_real",
            "observaciones", "created_at", "updated_at"
        ]
        read_only_fields = ["id", "created_at", "updated_at", "estado", "solicitante"]
