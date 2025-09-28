 
from django.core.management.base import BaseCommand
from accounts.models import Rol, Permisos

class Command(BaseCommand):
    help = 'Crear roles y permisos iniciales'

    def handle(self, *args, **options):
        # Crear roles
        roles = [
            {'nombre': 'Administrador', 'descripcion': 'Administrador del sistema'},
            {'nombre': 'Propietario', 'descripcion': 'Propietario de unidad'},
            {'nombre': 'Inquilino', 'descripcion': 'Inquilino de unidad'},
            {'nombre': 'Personal', 'descripcion': 'Personal del condominio'},
            {'nombre': 'Seguridad', 'descripcion': 'Personal de seguridad'},
        ]
        
        for rol_data in roles:
            Rol.objects.get_or_create(
                nombre=rol_data['nombre'],
                defaults={'descripcion': rol_data['descripcion']}
            )
        
        # Crear permisos
        permisos = [
            {'nombre': 'gestionar_usuarios', 'descripcion': 'Puede gestionar usuarios'},
            {'nombre': 'gestionar_unidades', 'descripcion': 'Puede gestionar unidades'},
            {'nombre': 'gestionar_vehiculos', 'descripcion': 'Puede gestionar vehículos'},
            {'nombre': 'gestionar_visitantes', 'descripcion': 'Puede gestionar visitantes'},
            {'nombre': 'ver_reportes', 'descripcion': 'Puede ver reportes'},
            {'nombre': 'gestionar_pagos', 'descripcion': 'Puede gestionar pagos'},
            {'nombre': 'control_acceso', 'descripcion': 'Control de acceso'},
        ]
        
        for permiso_data in permisos:
            Permisos.objects.get_or_create(
                nombre=permiso_data['nombre'],
                defaults={'descripcion': permiso_data['descripcion']}
            )
        
        self.stdout.write(
            self.style.SUCCESS('Roles y permisos creados exitosamente')
        )