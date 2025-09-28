from django.contrib import admin
from .models import Incidente, ComentarioIncidente

@admin.register(Incidente)
class IncidenteAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'severidad', 'estado', 'reportado_por', 'asignado_a', 'creado_en']
    list_filter = ['severidad', 'estado', 'zona', 'camara', 'creado_en']
    search_fields = ['titulo', 'descripcion', 'tags']

@admin.register(ComentarioIncidente)
class ComentarioIncidenteAdmin(admin.ModelAdmin):
    list_display = ['incidente', 'autor', 'creado_en']

