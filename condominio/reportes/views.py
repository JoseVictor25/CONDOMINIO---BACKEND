# reportes/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from .services import generar_reporte

class ReporteGenerarView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        data = generar_reporte(request.data)
        if "detail" in data:
            return Response(data, status=status.HTTP_400_BAD_REQUEST)
        return Response(data, status=200)
