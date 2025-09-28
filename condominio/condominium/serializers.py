from rest_framework import serializers
from .models import UnidadHabitacional, Propietario, Inquilino, Integrantes, Personal
from accounts.serializers import UserSerializer

class UnidadHabitacionalSerializer(serializers.ModelSerializer):
    class Meta:
        model = UnidadHabitacional
        fields = '__all__'

class PropietarioSerializer(serializers.ModelSerializer):
    usuario_data = UserSerializer(source='usuario', read_only=True)
    
    class Meta:
        model = Propietario
        fields = ['id', 'usuario', 'usuario_data', 'estado', 'created_at']

class InquilinoSerializer(serializers.ModelSerializer):
    usuario_data = UserSerializer(source='usuario', read_only=True)
    unidad_info = UnidadHabitacionalSerializer(source='unidad_habitacional', read_only=True)
    propietario_info = PropietarioSerializer(source='propietario', read_only=True)
    
    class Meta:
        model = Inquilino
        fields = '__all__'

class IntegrantesSerializer(serializers.ModelSerializer):
    unidad_info = UnidadHabitacionalSerializer(source='unidad_habitacional', read_only=True)
    
    class Meta:
        model = Integrantes
        fields = '__all__'

class PersonalSerializer(serializers.ModelSerializer):
    usuario_data = UserSerializer(source='usuario', read_only=True)
    
    class Meta:
        model = Personal
        fields = '__all__'
