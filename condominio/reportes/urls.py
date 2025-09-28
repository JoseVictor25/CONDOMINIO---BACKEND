# reportes/urls.py (opcional)
from django.urls import path
from .views import ReporteGenerarView

urlpatterns = [
    path("generar/", ReporteGenerarView.as_view(), name="reportes-generar"),
]
