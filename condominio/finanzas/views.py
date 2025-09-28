from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from facturacion.models import Factura
from .models import Pago
from .serializers import PagoCreateSerializer, PagoReadSerializer
from rest_framework import viewsets, permissions
from django.http import HttpResponse
from django.db.models import Sum, Count
import csv
from django.http import HttpResponse
from django_filters import rest_framework as filters


from django_filters import rest_framework as filters

from .models import Pago
from .serializers import PagoSerializer, PagoListSerializer

class PagoViewSet(viewsets.ModelViewSet):
    queryset = Pago.objects.select_related("factura", "usuario").all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return PagoCreateSerializer
        return PagoReadSerializer

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)

    # Si quieres aprobar/rechazar manualmente:
    @action(detail=True, methods=["post"], url_path="aprobar")
    def aprobar(self, request, pk=None):
        if not request.user.is_staff:
            return Response({"detail": "Solo admin puede aprobar."}, status=403)
        pago = self.get_object()
        if pago.estado == Pago.Estado.APROBADO:
            return Response({"detail": "El pago ya está aprobado."}, status=400)
        pago.estado = Pago.Estado.APROBADO
        pago.save()

        factura = pago.factura
        factura.estado = Factura.Estado.PAGADA
        factura.pagada_en = timezone.now()
        factura.save(update_fields=["estado", "pagada_en"])
        return Response({"detail": "Pago aprobado y factura marcada como pagada."})

    @action(detail=True, methods=["post"], url_path="rechazar")
    def rechazar(self, request, pk=None):
        if not request.user.is_staff:
            return Response({"detail": "Solo admin puede rechazar."}, status=403)
        pago = self.get_object()
        pago.estado = Pago.Estado.RECHAZADO
        pago.save()
        return Response({"detail": "Pago rechazado."})
    

class PagoFilter(filters.FilterSet):
    # rango por fecha: ?desde=2025-09-01&hasta=2025-09-30
    desde = filters.IsoDateTimeFilter(field_name="fecha", lookup_expr="gte")
    hasta = filters.IsoDateTimeFilter(field_name="fecha", lookup_expr="lte")

    class Meta:
        model = Pago
        fields = ["usuario", "factura", "metodo", "estado", "desde", "hasta"]


class IsAdminOrOwn(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or obj.usuario_id == request.user.id


class PagoViewSet(viewsets.ModelViewSet):
    queryset = Pago.objects.select_related("usuario", "factura").all()
    permission_classes = [IsAdminOrOwn]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = PagoFilter

    def get_serializer_class(self):
        return PagoListSerializer if self.action in ("list", "historial") else PagoSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        # Si no es staff, solo sus pagos
        if not self.request.user.is_staff:
            qs = qs.filter(usuario=self.request.user)
        return qs

    # /api/pagos/historial/?usuario=ID&desde=...&hasta=...&metodo=...&estado=...
    @action(detail=False, methods=["get"])
    def historial(self, request):
        qs = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(qs)
        ser = self.get_serializer(page or qs, many=True)
        if page is not None:
            return self.get_paginated_response(ser.data)
        return Response(ser.data)

    # /api/pagos/resumen/?usuario=ID&anio=2025&mes=09
    @action(detail=False, methods=["get"])
    def resumen(self, request):
        qs = self.get_queryset()

        anio = request.query_params.get("anio")
        mes  = request.query_params.get("mes")

        if anio:
            qs = qs.filter(fecha__year=int(anio))
        if mes:
            qs = qs.filter(fecha__month=int(mes))

        resumen = {
            "total_pagado": qs.filter(estado="confirmado").aggregate(total=Sum("monto"))["total"] or 0,
            "cantidad_pagos": qs.count(),
            "por_metodo": list(qs.values("metodo").annotate(total=Sum("monto"), n=Count("id")).order_by()),
            "por_estado": list(qs.values("estado").annotate(total=Sum("monto"), n=Count("id")).order_by())
        }
        return Response(resumen)

    # /api/pagos/exportar/?usuario=ID&desde=...&hasta=...  -> CSV
    @action(detail=False, methods=["get"])
    def exportar(self, request):
        qs = self.filter_queryset(self.get_queryset()).order_by("-fecha")

        # cabecera CSV
        response = HttpResponse(content_type="text/csv")
        fname = f"historial_pagos_{timezone.now().date()}.csv"
        response["Content-Disposition"] = f'attachment; filename="{fname}"'

        writer = csv.writer(response)
        writer.writerow(["ID", "Fecha", "Usuario", "Factura", "Método", "Estado", "Monto", "Moneda", "Referencia"])
        for p in qs:
            writer.writerow([
                p.id,
                timezone.localtime(p.fecha).strftime("%Y-%m-%d %H:%M"),
                p.usuario.username,
                getattr(p.factura, "numero", ""),
                p.metodo, p.estado,
                f"{p.monto:.2f}",
                p.moneda,
                p.referencia
            ])
        return response

from .models import CategoriaGasto, Proveedor, Gasto, GastoAuditLog
from .serializers import (
    CategoriaGastoSerializer, ProveedorSerializer,
    GastoSerializer, GastoAuditSerializer
)

# --- Permisos básicos: admin o staff pueden aprobar; usuarios pueden crear/ver ---
class IsStaffOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff

class IsAuthenticatedAny(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated


# --- Filtros ---
class GastoFilter(filters.FilterSet):
    desde = filters.DateFilter(field_name="fecha", lookup_expr="gte")
    hasta = filters.DateFilter(field_name="fecha", lookup_expr="lte")

    class Meta:
        model = Gasto
        fields = ["categoria", "proveedor", "estado", "desde", "hasta"]


# --- Cat/Proveedor ---
class CategoriaGastoViewSet(viewsets.ModelViewSet):
    queryset = CategoriaGasto.objects.all()
    serializer_class = CategoriaGastoSerializer
    permission_classes = [IsStaffOrReadOnly]

class ProveedorViewSet(viewsets.ModelViewSet):
    queryset = Proveedor.objects.all()
    serializer_class = ProveedorSerializer
    permission_classes = [IsStaffOrReadOnly]


# --- Gastos + Auditoría ---
class GastoViewSet(viewsets.ModelViewSet):
    queryset = Gasto.objects.select_related("categoria", "proveedor", "creado_por", "aprobado_por")
    serializer_class = GastoSerializer
    permission_classes = [IsAuthenticatedAny]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = GastoFilter

    def perform_destroy(self, instance):
        GastoAuditLog.objects.create(
            gasto=instance, accion="deleted", usuario=self.request.user,
            nota="Eliminado"
        )
        return super().perform_destroy(instance)

    # /api/gastos/auditoria/{pk}/
    @action(detail=True, methods=["get"])
    def auditoria(self, request, pk=None):
        logs = GastoAuditLog.objects.filter(gasto_id=pk).order_by("-timestamp")
        return Response(GastoAuditSerializer(logs, many=True).data)

    # /api/gastos/aprobar/{pk}/  (solo staff)
    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def aprobar(self, request, pk=None):
        gasto = self.get_object()
        before = GastoSerializer(gasto).data
        gasto.estado = Gasto.Estado.APROBADO
        gasto.aprobado_por = request.user
        gasto.save(update_fields=["estado", "aprobado_por", "updated_at"])
        after = GastoSerializer(gasto).data
        GastoAuditLog.objects.create(gasto=gasto, accion="status_changed",
                                     usuario=request.user, before=before, after=after, nota="Aprobado")
        return Response(GastoSerializer(gasto).data)

    # /api/gastos/rechazar/{pk}/ (solo staff)
    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def rechazar(self, request, pk=None):
        gasto = self.get_object()
        before = GastoSerializer(gasto).data
        gasto.estado = Gasto.Estado.RECHAZADO
        gasto.aprobado_por = request.user
        gasto.save(update_fields=["estado", "aprobado_por", "updated_at"])
        after = GastoSerializer(gasto).data
        GastoAuditLog.objects.create(gasto=gasto, accion="status_changed",
                                     usuario=request.user, before=before, after=after, nota="Rechazado")
        return Response(GastoSerializer(gasto).data)

    # /api/gastos/resumen/?desde=2025-09-01&hasta=2025-09-30&categoria=ID
    @action(detail=False, methods=["get"])
    def resumen(self, request):
        qs = self.filter_queryset(self.get_queryset())

        data = {
            "total": qs.aggregate(total=Sum("monto"))["total"] or 0,
            "por_categoria": list(qs.values("categoria__nombre").annotate(total=Sum("monto"), n=Count("id"))),
            "por_proveedor": list(qs.values("proveedor__nombre").annotate(total=Sum("monto"), n=Count("id"))),
            "por_estado": list(qs.values("estado").annotate(total=Sum("monto"), n=Count("id"))),
        }
        return Response(data)

    # /api/gastos/exportar/?desde=...&hasta=... -> CSV
    @action(detail=False, methods=["get"])
    def exportar(self, request):
        qs = self.filter_queryset(self.get_queryset()).order_by("-fecha")

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="gastos_{timezone.now().date()}.csv"'
        writer = csv.writer(response)
        writer.writerow(["ID","Fecha","Categoría","Proveedor","Descripción","Monto","Moneda","Estado","Creador"])
        for g in qs:
            writer.writerow([
                g.id, g.fecha.isoformat(), g.categoria.nombre,
                g.proveedor.nombre if g.proveedor else "",
                g.descripcion, f"{g.monto:.2f}", g.moneda, g.estado, g.creado_por.username
            ])
        return response


