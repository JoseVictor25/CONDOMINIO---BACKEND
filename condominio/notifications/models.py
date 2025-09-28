from django.db import models
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

User = settings.AUTH_USER_MODEL

class Notification(models.Model):
    # A quién va dirigida: si es null => broadcast (para todos)
    destinatario = models.ForeignKey(User, null=True, blank=True,
                                     on_delete=models.CASCADE, related_name='notificaciones')
    titulo = models.CharField(max_length=120)
    cuerpo = models.TextField()
    TIPO_CHOICES = [
        ('sistema', 'Sistema'),
        ('aviso', 'Aviso'),
        ('pago', 'Pago'),
        ('multa', 'Multa'),
        ('mantenimiento', 'Mantenimiento'),
    ]
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='aviso')

    PRIORIDAD_CHOICES = [('low','Baja'),('normal','Normal'),('high','Alta')]
    prioridad = models.CharField(max_length=10, choices=PRIORIDAD_CHOICES, default='normal')

    # canal: inapp/email/push (por ahora inapp+email opcional)
    canal = models.CharField(max_length=20, default='inapp')  # 'inapp' | 'email' | 'both'

    programada_at = models.DateTimeField(null=True, blank=True)  # si quieres programar
    enviada_at = models.DateTimeField(null=True, blank=True)
    leida = models.BooleanField(default=False)

    # quién creó (opcional)
    creada_por = models.ForeignKey(User, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name='notificaciones_creadas')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        target = 'Todos' if self.destinatario is None else self.destinatario
        return f"[{self.tipo}] {self.titulo} → {target}"

    def enviar_email_si_corresponde(self):
        if self.canal in ('email', 'both') and self.destinatario and self.destinatario.email:
            try:
                send_mail(
                    subject=self.titulo,
                    message=self.cuerpo,
                    from_email=None,  # usa DEFAULT_FROM_EMAIL
                    recipient_list=[self.destinatario.email],
                    fail_silently=True,
                )
            except Exception:
                pass
        self.enviada_at = timezone.now()
        self.save(update_fields=['enviada_at'])
