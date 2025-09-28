from django.contrib import admin
from .models import UnidadHabitacional, Propietario, Inquilino, Integrantes, Personal

@admin.register(UnidadHabitacional)
class UnidadHabitacionalAdmin(admin.ModelAdmin):
    list_display = ['numero', 'bloque', 'estado', 'created_at']
    list_filter = ['estado', 'bloque', 'created_at']
    search_fields = ['numero', 'bloque']

@admin.register(Propietario)
class PropietarioAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'estado', 'created_at']
    list_filter = ['estado', 'created_at']
    search_fields = ['usuario__first_name', 'usuario__last_name', 'usuario__email']

@admin.register(Inquilino)
class InquilinoAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'unidad_habitacional', 'propietario', 'estado', 'fecha_inicio']
    list_filter = ['estado', 'fecha_inicio', 'created_at']
    search_fields = ['usuario__first_name', 'usuario__last_name']

@admin.register(Integrantes)
class IntegrantesAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'unidad_habitacional', 'relacion', 'created_at']
    list_filter = ['relacion', 'created_at']
    search_fields = ['nombre']

@admin.register(Personal)
class PersonalAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'ocupacion', 'horario_entrada', 'horario_salida']
    search_fields = ['usuario__first_name', 'usuario__last_name', 'ocupacion']
