from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import authenticate
from .models import User, Rol, Permisos, RolUsuario
#añadi esto para el serializador de permisos
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from rest_framework import serializers

class UserSerializer(serializers.ModelSerializer):
    """Serializer para el modelo User"""
    password = serializers.CharField(write_only=True)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'telefono', 'carnet', 'estado', 'password', 'password_confirm',
            'created_at', 'updated_at'
        ]
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def validate(self, attrs):
        if 'password' in attrs and 'password_confirm' in attrs:
            if attrs['password'] != attrs['password_confirm']:
                raise serializers.ValidationError("Las contraseñas no coinciden.")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm', None)
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user

class RolSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rol
        fields = '__all__'

class PermisosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permisos
        fields = '__all__'

class RolUsuarioSerializer(serializers.ModelSerializer):
    rol_nombre = serializers.CharField(source='rol.nombre', read_only=True)
    permisos_list = PermisosSerializer(source='permisos', many=True, read_only=True)
    
    class Meta:
        model = RolUsuario
        fields = ['id', 'usuario', 'rol', 'rol_nombre', 'permisos', 'permisos_list']

##añadi esto para el serializador de permisos
class PermissionReadSerializer(serializers.ModelSerializer):
    app_label = serializers.SerializerMethodField()
    model = serializers.SerializerMethodField()
    class Meta:
        model = Permission
        fields = ["id", "codename", "name", "app_label", "model"]
    def get_app_label(self, obj): return obj.content_type.app_label
    def get_model(self, obj): return obj.content_type.model

class PermissionCreateSerializer(serializers.Serializer):
    codename = serializers.CharField(max_length=100)
    name = serializers.CharField(max_length=150)
    app_label = serializers.CharField(max_length=100)
    model = serializers.CharField(max_length=100)

    def validate(self, data):
        ct = ContentType.objects.get(
            app_label=data["app_label"],
            model=data["model"].lower(),
        )
        if Permission.objects.filter(content_type=ct, codename=data["codename"]).exists():
            raise serializers.ValidationError("El permiso ya existe para ese modelo.")
        data["content_type"] = ct
        return data

    def create(self, validated_data):
        validated_data.pop("app_label", None)
        validated_data.pop("model", None)
        ct = validated_data.pop("content_type")
        return Permission.objects.create(content_type=ct, **validated_data)