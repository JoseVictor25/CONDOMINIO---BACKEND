from rest_framework import serializers
from .models import Notification

class NotificationSerializer(serializers.ModelSerializer):
    destinatario_username = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = [
            'id', 'destinatario', 'destinatario_username',
            'titulo', 'cuerpo', 'tipo', 'prioridad', 'canal',
            'programada_at', 'enviada_at', 'leida', 'creada_por', 'created_at'
        ]
        read_only_fields = ('id', 'enviada_at', 'leida', 'creada_por', 'created_at')

    def get_destinatario_username(self, obj):
        return getattr(obj.destinatario, 'username', None)

    def create(self, validated_data):
        request = self.context['request']
        validated_data['creada_por'] = request.user
        notif = super().create(validated_data)
        # Si no está programada, la “enviamos” ahora (marca enviada_at y manda email si procede)
        if not notif.programada_at:
            notif.enviar_email_si_corresponde()
        return notif
