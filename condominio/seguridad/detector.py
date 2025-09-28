from datetime import timedelta
from django.utils import timezone
from .models import SensorEvent, AnomalyRule, AnomalyEvent

def ai_score_placeholder(event: SensorEvent) -> float:
    """
    Placeholder de IA: sube score si el payload trae flags de cámaras (loitering, tailgating) o si es raro.
    Reemplázalo por tu modelo real (microservicio).
    """
    p = event.payload or {}
    if p.get("camera_flag") in {"loitering", "tailgating"}:
        return 0.9
    if event.type == "access" and p.get("action") == "denied":
        return 0.7
    return 0.2

def detect_by_rules_for_event(event: SensorEvent):
    """
    Evalúa reglas activas sobre un evento específico y crea AnomalyEvent cuando corresponda.
    Retorna lista de anomalías creadas.
    """
    out = []
    now = timezone.now()
    rules = AnomalyRule.objects.filter(activo=True)

    for r in rules:
        t = (r.tipo or "").lower()
        params = r.params or {}

        if t == "failed_logins":
            # params: threshold (int), window_min (int)
            thr = int(params.get("threshold", 3))
            win = int(params.get("window_min", 5))
            if event.type == "auth" and event.payload.get("status") == "failed":
                since = now - timedelta(minutes=win)
                q = SensorEvent.objects.filter(
                    type="auth",
                    occurred_at__gte=since,
                    payload__status="failed",
                    payload__username=event.payload.get("username"),
                ).count()
                if q >= thr:
                    ae = AnomalyEvent.objects.create(
                        rule=r,
                        titulo=f"Multiples intentos fallidos de {event.payload.get('username')}",
                        detalle={"count": q, "window_min": win},
                        score=0.8
                    )
                    ae.related_events.add(event)
                    out.append(ae)

        elif t == "off_hours_access":
            # params: from="22:00", to="06:00"
            if event.type == "access" and event.payload.get("action") == "granted":
                hhmm = event.occurred_at.astimezone().strftime("%H:%M")
                start = params.get("from", "22:00")
                end = params.get("to", "06:00")
                # Ventana nocturna simple (22:00-23:59 ó 00:00-06:00)
                is_off = (hhmm >= start) or (hhmm <= end)
                if is_off:
                    ae = AnomalyEvent.objects.create(
                        rule=r,
                        titulo=f"Acceso fuera de horario en {event.source}",
                        detalle={"hora": hhmm, "rango": f"{start}-{end}"},
                        score=0.75
                    )
                    ae.related_events.add(event)
                    out.append(ae)

        elif t == "door_open_too_long":
            # params: max_seconds (int)
            if event.type == "door" and event.payload.get("status") == "open":
                maxs = int(params.get("max_seconds", 60))
                open_secs = int(event.payload.get("elapsed", 0))
                if open_secs >= maxs:
                    ae = AnomalyEvent.objects.create(
                        rule=r,
                        titulo=f"Puerta {event.source} abierta {open_secs}s",
                        detalle={"max_seconds": maxs},
                        score=0.7
                    )
                    ae.related_events.add(event)
                    out.append(ae)

        elif t == "camera_flag":
            # params: flags permitidos p.ej. ["loitering","tailgating"]
            if event.type == "camera":
                flags = set(params.get("flags", []))
                f = event.payload.get("camera_flag")
                if f in flags:
                    ae = AnomalyEvent.objects.create(
                        rule=r,
                        titulo=f"Alerta cámara ({f}) en {event.source}",
                        detalle={"flag": f},
                        score=0.85
                    )
                    ae.related_events.add(event)
                    out.append(ae)

        # más reglas que necesites...

    # “IA” simple por evento individual
    score = ai_score_placeholder(event)
    if score >= 0.8:
        ae = AnomalyEvent.objects.create(
            rule=None,
            titulo=f"Anomalía IA en {event.type}@{event.source}",
            detalle={"reason": "AI score high"},
            score=score
        )
        ae.related_events.add(event)
        out.append(ae)

    return out
