from django.contrib import admin
from .models import AccesoTag, Visitante

@admin.register(AccesoTag)
class AccesoTagAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'tipo', 'usuario', 'unidad_habitacional', 'estado']
    list_filter = ['tipo', 'estado', 'created_at']
    search_fields = ['codigo']

@admin.register(Visitante)
class VisitanteAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'ci', 'unidad_habitacional', 'estado', 'fecha_entrada']
    list_filter = ['estado', 'fecha_entrada', 'created_at']
    search_fields = ['nombre', 'ci']
