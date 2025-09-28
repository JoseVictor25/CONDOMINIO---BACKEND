from rest_framework import serializers
from .models import Reporte

class ReporteSerializer(serializers.ModelSerializer):
    solicitado_por_username = serializers.CharField(source="solicitado_por.username", read_only=True)

    class Meta:
        model = Reporte
        fields = [
            "id","tipo","params","solicitado_por","solicitado_por_username",
            "generado_en","formato","archivo","resumen_json"
        ]
        read_only_fields = ["id","solicitado_por_username","generado_en","archivo","resumen_json"]
