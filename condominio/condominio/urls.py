# condominio/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

from rest_framework_simplejwt.views import (
TokenObtainPairView, TokenRefreshView, TokenVerifyView)
from accounts.views import RolViewSet, RolUsuarioViewSet
from accounts.views import UserViewSet, LogoutView
from accounts.views import PasswordResetRequestView, PasswordResetConfirmView
from accounts.views import PermissionViewSet  
from comunication.views import MensajeViewSet 
from notifications.views import NotificationViewSet
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from areas_comunes.views import AreaComunViewSet, ReservaViewSet
from multas.views import MultaViewSet
from facturacion.views import FacturaViewSet
from rest_framework.routers import DefaultRouter
from django.urls import path, include
from finanzas.views import PagoViewSet
from finanzas.views import (
    CategoriaGastoViewSet, ProveedorViewSet, GastoViewSet
)
from bitacora.views import BitacoraViewSet
from reportes.views import ReporteGenerarView
from servicios.views import ProveedorExternoViewSet, ServicioExternoViewSet, SolicitudServicioViewSet
from mantenimiento.views import TipoMantenimientoViewSet, OrdenMantenimientoViewSet
from condominium.views import (
    UnidadHabitacionalViewSet, PropietarioViewSet, InquilinoViewSet,
    IntegrantesViewSet, PersonalViewSet
)
from vehicles.views import VehiculoViewSet
from acceso_facial.views import AccessTerminalViewSet, UserFaceViewSet, AccessEventViewSet
#from seguridad.views import SensorEventViewSet, AnomalyRuleViewSet, AnomalyEventViewSet
from vision.views import CameraViewSet, CameraEventViewSet, IncidentViewSet, ZoneViewSet
from visitas.views import VisitaViewSet
from lpr.views import LprEventViewSet, AccessLogViewSet, CamaraViewSet
from rest_framework.routers import DefaultRouter
from seguridad.views import ZonaViewSet, CamaraVigilanciaViewSet
from django.conf import settings
from incidentes.views import IncidenteViewSet






#from accounts.views import PermissionViewSet

# Si luego usas LogoutAllView, impórtalo también

schema_view = get_schema_view(
    openapi.Info(
        title="Smart Condominium API",
        default_version='v1',
        description="API para gestión de condominios inteligentes",
        contact=openapi.Contact(email="admin@smartcondominium.com"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='users')  # mejor con basename
router.register(r'roles', RolViewSet) 
router.register(r'permissions',  PermissionViewSet, basename='permissions') 
router.register(r'rol-usuario',  RolUsuarioViewSet) 
router.register(r'unidades',     UnidadHabitacionalViewSet, basename='unidades')
router.register(r'propietarios', PropietarioViewSet,        basename='propietarios')
router.register(r'inquilinos',   InquilinoViewSet,          basename='inquilinos')
router.register(r'familia',      IntegrantesViewSet,        basename='familia')
router.register(r'personal',     PersonalViewSet,           basename='personal')
router.register(r'vehiculos',    VehiculoViewSet, basename='vehiculos')


#router.register(r'areas', AreaComunViewSet, basename='areas')
#router.register(r'reservas', ReservaViewSet, basename='reservas')

# # router.register(r'unidades', UnidadHabitacionalViewSet)
# # router.register(r'propietarios', PropietarioViewSet) 
# # router.register(r'inquilinos', InquilinoViewSet) 
# # router.register(r'integrantes', IntegrantesViewSet) 
# # router.register(r'personal', PersonalViewSet) 
# # router.register(r'vehiculos', VehiculoViewSet) 
# # router.register(r'tags', AccesoTagViewSet) 
# # router.register(r'visitantes', VisitanteViewSet)

# condominio 2Do Cliclo

router.register(r'comunicacion/mensajes', MensajeViewSet, basename='mensajes')
router.register(r'notificaciones', NotificationViewSet, basename='notificaciones')
router.register(r'areas', AreaComunViewSet, basename='areas')
router.register(r'reservas', ReservaViewSet, basename='reservas')
router.register(r'multas', MultaViewSet, basename='multas')
router.register(r'facturas', FacturaViewSet, basename='facturas')
#router.register(r'cuotas', CuotaViewSet, basename='cuota')
router.register(r'pagos', PagoViewSet, basename='pagos')
router.register(r'gastos', GastoViewSet, basename='gastos')
router.register(r'gastos/categorias', CategoriaGastoViewSet, basename='gasto-categorias')
router.register(r'gastos/proveedores', ProveedorViewSet, basename='gasto-proveedores')
router.register(r'bitacora', BitacoraViewSet, basename='bitacora')
router.register(r'servicios/proveedores', ProveedorExternoViewSet, basename='proveedores-externos')
router.register(r'servicios/catalogo',   ServicioExternoViewSet,  basename='servicios-externos')
router.register(r'servicios/solicitudes', SolicitudServicioViewSet, basename='solicitudes-servicio')
router.register(r'mantenimiento/tipos', TipoMantenimientoViewSet, basename='mtto-tipos')
router.register(r'mantenimiento/ordenes', OrdenMantenimientoViewSet, basename='mtto-ordenes')

# condominio 3er Ciclo
router.register(r'facial/terminals', AccessTerminalViewSet, basename='facial-terminals')
router.register(r'facial/profiles',  UserFaceViewSet,     basename='facial-profiles')
router.register(r'facial/events',    AccessEventViewSet,  basename='facial-events')
#router.register(r'seguridad/events',   SensorEventViewSet,  basename='seg-events')
#router.register(r'seguridad/rules',    AnomalyRuleViewSet,  basename='seg-rules')
#router.register(r'seguridad/anomalias',AnomalyEventViewSet, basename='seg-anomalias')
router.register(r'vision/cameras',   CameraViewSet,    basename='vision-cameras')
router.register(r'vision/zones',     ZoneViewSet,      basename='vision-zones')
router.register(r'vision/events',    CameraEventViewSet, basename='vision-events')
router.register(r'vision/incidents', IncidentViewSet,  basename='vision-incidents')
router.register(r'visitas', VisitaViewSet, basename='visitas')
router.register(r'lpr/events', LprEventViewSet, basename='lpr-events')
router.register(r'lpr/accesos', AccessLogViewSet, basename='lpr-accesos')
#router.register(r'camaras', CamaraViewSet, basename='camaras') 
router.register(r"seguridad/zonas", ZonaViewSet, basename="zonas")
router.register(r"seguridad/camaras", CamaraVigilanciaViewSet, basename="camaras")
router.register(r'incidentes', IncidenteViewSet, basename='incidentes')




#router.register(r'areas', AreaComunViewSet)
#router.register(r'areas/reservas', ReservaViewSet)
#router.register(r'multas', MultaViewSet)
#router.register(r'facturas', FacturaViewSet)
#router.register(r'pagos', PagoViewSet)
#router.register(r'gastos', GastoViewSet)# si usas auditoría con gastos
#router.register(r'bitacora', BitacoraViewSet)
#router.register(r'reportes', ReporteViewSet)      # metadatos de reportes
#router.register(r'servicios', ServicioViewSet)
#router.register(r'mantenimiento', MantenimientoViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Docs
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),

    # AUTH (JWT + reset)
    path('api/auth/login/',   TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(),    name='token_refresh'),
    path('api/auth/verify/',  TokenVerifyView.as_view(),     name='token_verify'),
    path('api/auth/logout/',  LogoutView.as_view(),          name='auth_logout'),
    path('api/auth/password-reset/', PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('api/auth/password-reset-confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    #2do ciclo
    path('api/reportes/generar/', ReporteGenerarView.as_view(), name='reportes-generar'),
    #path('api/auth/roles/',
    # API de tus viewsets
    
    
    path('api/', include(router.urls)),
]

# Servir media en dev — ¡NO sobrescribas urlpatterns!
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
