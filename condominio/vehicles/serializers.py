from rest_framework import serializers
from .models import Vehiculo
from condominium.serializers import UnidadHabitacionalSerializer

class VehiculoSerializer(serializers.ModelSerializer):
    unidad_info = UnidadHabitacionalSerializer(source='unidad_habitacional', read_only=True)
    
    class Meta:
        model = Vehiculo
        fields = '__all__'
