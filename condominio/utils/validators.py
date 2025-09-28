 
from django.core.exceptions import ValidationError
import re

def validate_placa_bolivia(value):
    """Validador para placas de vehículos de Bolivia"""
    # Formato: ABC-123 o ABC123
    pattern = r'^[A-Z]{3}-?\d{3,4}
    if not re.match(pattern, value.upper()):
        raise ValidationError('Formato de placa inválido. Use formato ABC-123 o ABC123')

def validate_ci_bolivia(value):
    """Validador para CI de Bolivia"""
    if not value.isdigit() or len(value) < 6 or len(value) > 8:
        raise ValidationError('CI debe tener entre 6 y 8 dígitos')