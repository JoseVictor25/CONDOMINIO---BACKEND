from datetime import timedelta
from django.utils import timezone
from .models import CameraEvent, Incident

# Umbrales por etiqueta (ajústalos a tu modelo)
DEFAULT_THRESHOLDS = {
    "perro_suelto": 0.60,
    "auto_mal_estacionado": 0.65,
    "loitering": 0.70,
    "intrusion": 0.70,
    "basura": 0.60,
    "otro": 0.80
}

# Ventana para NO abrir incidentes duplicados (por cámara + label)
DEDUP_WINDOW_MIN = 5

def _should_open_incident(evt: CameraEvent) -> bool:
    th = DEFAULT_THRESHOLDS.get(evt.label, 0.7)
    if evt.score < th:
        return False
    # deduplicación
    since = timezone.now() - timedelta(minutes=DEDUP_WINDOW_MIN)
    dup = Incident.objects.filter(
        camara=evt.camara, label=evt.label, created_at__gte=since
    ).exclude(estado=Incident.Estado.RESUELTO).exists()
    return not dup

def _incident_title(evt: CameraEvent) -> str:
    # títulos bonitos
    mapping = {
        "perro_suelto": "Perro suelto detectado",
        "auto_mal_estacionado": "Vehículo mal estacionado",
        "loitering": "Persona merodeando (loitering)",
        "intrusion": "Posible intrusión detectada",
        "basura": "Basura detectada",
        "otro": "Actividad inusual"
    }
    return mapping.get(evt.label, "Actividad inusual")

def handle_camera_event(evt: CameraEvent, user=None):
    """
    Decide si abrir/adjuntar a un incidente. Retorna el incidente afectado (o None).
    """
    if _should_open_incident(evt):
        inc = Incident.objects.create(
            zona=evt.camara.zona,
            camara=evt.camara,
            label=evt.label,
            titulo=_incident_title(evt),
            descripcion="Evento originado por cámara",
            prioridad=1 if evt.label in {"intrusion", "loitering"} else 2,
            score=evt.score,
            creado_por=user
        )
        inc.relacionados.add(evt)
        return inc
    else:
        # si ya existe uno abierto reciente, adjunta
        since = timezone.now() - timedelta(minutes=DEDUP_WINDOW_MIN)
        qs = Incident.objects.filter(
            camara=evt.camara, label=evt.label, created_at__gte=since
        ).exclude(estado=Incident.Estado.RESUELTO).order_by("-created_at")
        if qs.exists():
            inc = qs.first()
            inc.relacionados.add(evt)
            # actualiza score si este evento trae mayor confianza
            if evt.score > inc.score:
                inc.score = evt.score
                inc.save(update_fields=["score"])
            return inc
    return None
