from rest_framework import serializers
from .models import AccesoTag, Visitante
from accounts.serializers import UserSerializer
from condominium.serializers import UnidadHabitacionalSerializer

class AccesoTagSerializer(serializers.ModelSerializer):
    usuario_data = UserSerializer(source='usuario', read_only=True)
    unidad_info = UnidadHabitacionalSerializer(source='unidad_habitacional', read_only=True)
    
    class Meta:
        model = AccesoTag
        fields = '__all__'

class VisitanteSerializer(serializers.ModelSerializer):
    unidad_info = UnidadHabitacionalSerializer(source='unidad_habitacional', read_only=True)
    
    class Meta:
        model = Visitante
        fields = '__all__'
