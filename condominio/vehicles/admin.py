from django.contrib import admin
from .models import Vehiculo

@admin.register(Vehiculo)
class VehiculoAdmin(admin.ModelAdmin):
    list_display = ['placa', 'marca', 'modelo', 'color', 'unidad_habitacional', 'estado']
    list_filter = ['estado', 'marca', 'created_at']
    search_fields = ['placa', 'marca', 'modelo']
