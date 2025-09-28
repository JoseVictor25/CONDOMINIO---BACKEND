# reportes/services.py
from datetime import date
from django.db.models import Sum, Count
from django.utils.dateparse import parse_date

# IMPORTA SOLO LO QUE REALMENTE EXISTE EN TU PROYECTO
from finanzas.models import Pago               # CU23
from multas.models import Multa                # CU21
from areas_comunes.models import Reserva, AreaComun  # CU20

def _rango_fechas(params):
    """
    Lee 'desde' y 'hasta' (YYYY-MM-DD).
    Si faltan, no filtra por fecha.
    """
    f_ini = parse_date(params.get("desde")) if params.get("desde") else None
    f_fin = parse_date(params.get("hasta")) if params.get("hasta") else None
    return f_ini, f_fin


# ---------- Reporte de INGRESOS (Pagos) ----------
def reporte_ingresos(params):
    f_ini, f_fin = _rango_fechas(params)

    qs = Pago.objects.all()
    # Ajusta el nombre del campo de fecha según tu modelo (fecha_pago, created_at, etc.)
    if f_ini:
        qs = qs.filter(created_at__date__gte=f_ini) if hasattr(Pago, "created_at") else qs.filter(fecha__gte=f_ini)
    if f_fin:
        qs = qs.filter(created_at__date__lte=f_fin) if hasattr(Pago, "created_at") else qs.filter(fecha__lte=f_fin)

    total = qs.aggregate(total=Sum("monto"))["total"] or 0
    por_metodo = (
        qs.values("metodo")
          .annotate(total=Sum("monto"), n=Count("id"))
          .order_by("-total")
    )

    return {
        "tipo": "ingresos",
        "desde": f_ini, "hasta": f_fin,
        "total": total,
        "detalle_por_metodo": list(por_metodo),
        "items": list(qs.values("id", "metodo", "monto", "moneda", "referencia")[:200]),
    }


# ---------- Reporte de MULTAS ----------
def reporte_multas(params):
    f_ini, f_fin = _rango_fechas(params)

    qs = Multa.objects.all()
    # Ajusta el nombre del campo de fecha si es distinto (p. ej. fecha)
    if f_ini:
        qs = qs.filter(fecha__gte=f_ini)
    if f_fin:
        qs = qs.filter(fecha__lte=f_fin)

    total = qs.aggregate(total=Sum("monto"))["total"] or 0
    por_estado = (
        qs.values("estado")
          .annotate(total=Sum("monto"), n=Count("id"))
          .order_by("-total")
    )

    return {
        "tipo": "multas",
        "desde": f_ini, "hasta": f_fin,
        "total": total,
        "detalle_por_estado": list(por_estado),
        "items": list(qs.values("id", "motivo", "monto", "estado")[:200]),
    }


# ---------- Reporte de RESERVAS DE ÁREAS COMUNES ----------
def reporte_reservas(params):
    f_ini, f_fin = _rango_fechas(params)

    qs = Reserva.objects.select_related("area").all()
    # Ajusta nombres de fecha (fecha_inicio/fecha_fin)
    if f_ini:
        qs = qs.filter(fecha_inicio__date__gte=f_ini) if hasattr(Reserva, "fecha_inicio") else qs
    if f_fin:
        qs = qs.filter(fecha_fin__date__lte=f_fin) if hasattr(Reserva, "fecha_fin") else qs

    por_area = (
        qs.values("area__nombre")
          .annotate(n=Count("id"))
          .order_by("-n")
    )

    return {
        "tipo": "reservas",
        "desde": f_ini, "hasta": f_fin,
        "total_reservas": qs.count(),
        "uso_por_area": list(por_area),
        "items": list(qs.values("id", "area_id", "area__nombre", "fecha_inicio", "fecha_fin")[:200]),
    }


DISPATCH = {
    "ingresos":  reporte_ingresos,
    "multas":    reporte_multas,
    "reservas":  reporte_reservas,
    # si luego agregas 'gastos', 'facturas', etc., añádelos aquí
}

def generar_reporte(params):
    tipo = (params.get("tipo") or "").lower().strip()
    if tipo not in DISPATCH:
        return {"detail": f"Tipo de reporte no soportado: '{tipo}'. Usa: {', '.join(DISPATCH.keys())}"}
    return DISPATCH[tipo](params)
