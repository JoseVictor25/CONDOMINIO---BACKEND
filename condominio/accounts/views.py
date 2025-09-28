from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import authenticate
from django.core.mail import send_mail
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.conf import settings
from .models import User, Rol, Permisos, RolUsuario
from .serializers import UserSerializer, RolSerializer, PermisosSerializer, RolUsuarioSerializer
from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
#Esto se agrego para cerrar sesion
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
#añadi
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.core.mail import send_mail
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
#añadi esto para el serializador de permisos
from django.contrib.auth.models import Permission
from rest_framework import viewsets, permissions
from .serializers import PermissionReadSerializer, PermissionCreateSerializer
from rest_framework import viewsets, permissions, status


class CustomTokenObtainPairView(TokenObtainPairView):
    """Vista personalizada para inicio de sesión"""
    
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            user = authenticate(
                username=request.data.get('username'),
                password=request.data.get('password')
            )
            if user:
                user_data = UserSerializer(user).data
                response.data['user'] = user_data
        return response

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def logout_view(request):
    """Vista para cerrar sesión"""
    try:
        refresh_token = request.data.get('refresh_token')
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({'message': 'Sesión cerrada exitosamente'}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': 'Error al cerrar sesión'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def password_reset_request(request):
    """Vista para solicitar recuperación de contraseña"""
    email = request.data.get('email')
    try:
        user = User.objects.get(email=email)
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        
        # Enviar email con token (implementar según tus necesidades)
        reset_url = f"http://localhost:3000/reset-password/{uid}/{token}/"
        send_mail(
            'Recuperación de Contraseña - Smart Condominium',
            f'Para restablecer tu contraseña, visita: {reset_url}',
            settings.EMAIL_HOST_USER,
            [email],
            fail_silently=False,
        )
        
        return Response({'message': 'Email de recuperación enviado'}, status=status.HTTP_200_OK)
    except User.DoesNotExist:
        return Response({'error': 'Usuario no encontrado'}, status=status.HTTP_404_NOT_FOUND)

# ViewSets para CRUD completo

class UserViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de usuarios"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['estado', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'carnet']
    ordering_fields = ['username', 'created_at']

class RolViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de roles"""
    queryset = Rol.objects.all()
    serializer_class = RolSerializer
    filter_backends = [SearchFilter]
    search_fields = ['nombre']

class PermisosViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de permisos"""
    queryset = Permisos.objects.all()
    serializer_class = PermisosSerializer
    filter_backends = [SearchFilter]
    search_fields = ['nombre']

class RolUsuarioViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de roles de usuario"""
    queryset = RolUsuario.objects.select_related('usuario', 'rol').prefetch_related('permisos')
    serializer_class = RolUsuarioSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['usuario', 'rol']


class LogoutView(APIView):
    """
    Cierra sesión invalidando el refresh token recibido.
    Requiere Authorization: Bearer <access>
    Body: { "refresh": "<refresh_token>" }
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh = request.data.get("refresh")
        if not refresh:
            return Response({"detail": "Missing 'refresh' token"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            token = RefreshToken(refresh)
            token.blacklist()
            return Response({"detail": "Logout ok"}, status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response({"detail": "Invalid or expired refresh token"}, status=status.HTTP_400_BAD_REQUEST)


class LogoutAllView(APIView):
    """
    (Opcional) Cierra sesión en TODOS los dispositivos/sesiones del usuario actual.
    No requiere body. Requiere Authorization: Bearer <access>
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        tokens = OutstandingToken.objects.filter(user=request.user)
        for t in tokens:
            try:
                BlacklistedToken.objects.get_or_create(token=t)
            except Exception:
                pass
        return Response({"detail": "All sessions logged out"}, status=status.HTTP_205_RESET_CONTENT)
#añadi esto
User = get_user_model()
token_generator = PasswordResetTokenGenerator()

class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]  # sin login

    def post(self, request):
        email = request.data.get("email")
        if not email:
            return Response({"detail": "Email requerido"}, status=400)

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # No revelar existencia del email
            return Response({"detail": "Si el email existe, se envió el enlace"}, status=200)

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = token_generator.make_token(user)

        # En dev: imprime o envía por correo
        reset_url = f"http://localhost:3000/reset-password?uid={uid}&token={token}"
        send_mail(
            subject="Recuperar contraseña",
            message=f"Usa este enlace para cambiar tu contraseña: {reset_url}",
            from_email=None,
            recipient_list=[email],
            fail_silently=False,
        )
        # En desarrollo devolvemos uid/token para que pruebes con Postman
        return Response({"detail": "Correo enviado", "uid": uid, "token": token}, status=200)


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        uid = request.data.get("uid")
        token = request.data.get("token")
        new_password = request.data.get("new_password")
        if not all([uid, token, new_password]):
            return Response({"detail": "uid, token y new_password son requeridos"}, status=400)

        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)
        except Exception:
            return Response({"detail": "uid inválido"}, status=400)

        if not token_generator.check_token(user, token):
            return Response({"detail": "token inválido o expirado"}, status=400)

        user.set_password(new_password)
        user.save()
        return Response({"detail": "Contraseña actualizada"}, status=200)
    
#añadi esto para el viewset de permisos
class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.select_related("content_type").all()
    permission_classes = [permissions.IsAdminUser]

    def get_serializer_class(self):
        # Usa el serializer de creación solo para validar entrada
        if getattr(self, "request", None) and self.request.method == "POST":
            return PermissionCreateSerializer
        return PermissionReadSerializer

    def create(self, request, *args, **kwargs):
        # 1) Validar y crear con el serializer de entrada
        write_ser = PermissionCreateSerializer(data=request.data)
        write_ser.is_valid(raise_exception=True)
        perm = write_ser.save()

        # 2) Responder con el serializer de lectura (evita AttributeError)
        read_ser = PermissionReadSerializer(perm)
        headers = self.get_success_headers(read_ser.data)
        return Response(read_ser.data, status=status.HTTP_201_CREATED, headers=headers)