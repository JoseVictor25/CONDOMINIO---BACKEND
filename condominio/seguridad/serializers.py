from rest_framework import serializers
from .models import SensorEvent, AnomalyRule, AnomalyEvent
from rest_framework import serializers
from .models import Zona, CamaraVigilancia

class SensorEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = SensorEvent
        fields = "__all__"

class AnomalyRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnomalyRule
        fields = "__all__"

class AnomalyEventSerializer(serializers.ModelSerializer):
    rule_nombre = serializers.ReadOnlyField(source="rule.nombre", default=None)
    class Meta:
        model = AnomalyEvent
        fields = ["id","rule","rule_nombre","titulo","detalle","score",
                  "estado","created_at","acknowledged_by","resolved_by","resolved_at","related_events"]
        read_only_fields = ["score","created_at","acknowledged_by","resolved_by","resolved_at","related_events"]



class ZonaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Zona
        fields = "__all__"


class CamaraVigilanciaSerializer(serializers.ModelSerializer):
    zona_info = ZonaSerializer(source="zona", read_only=True)

    class Meta:
        model = CamaraVigilancia
        fields = [
            "id", "nombre", "ip", "rtsp_url", "tipo",
            "zona", "zona_info", "activa", "health_status",
            "ultima_revision", "created_at"
        ]

