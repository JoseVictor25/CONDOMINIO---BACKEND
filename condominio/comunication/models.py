# communication/models.py
from django.db import models
from accounts.models import User

class Mensaje(models.Model):
    remitente = models.ForeignKey(User, related_name="mensajes_enviados", on_delete=models.CASCADE)
    destinatario = models.ForeignKey(User, related_name="mensajes_recibidos", on_delete=models.CASCADE)
    asunto = models.CharField(max_length=120)
    cuerpo = models.TextField()
    leido = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
