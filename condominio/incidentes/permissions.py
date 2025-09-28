from rest_framework import permissions

class IsOwnerOrSecurity(permissions.BasePermission):
    """
    - El dueño del reporte puede leer y editar su propio incidente (mientras esté NUEVO).
    - Seguridad/Admin puede leer y cambiar estado/asignar.
    Ajusta a tu lógica real de roles.
    """
    def has_object_permission(self, request, view, obj):
        if request.user and request.user.is_superuser:
            return True
        if request.method in permissions.SAFE_METHODS:
            return True
        # Dueño puede editar si sigue 'nuevo'
        if obj.reportado_por_id == request.user.id and obj.estado == "nuevo":
            return True
        # Operaciones de estado/asignación para seguridad/admin (ejemplo: has_perm)
        return request.user.has_perm('incidentes.change_incidente')
