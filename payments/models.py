from django.db import models
import uuid


class Payment(models.Model):
    """Yon peman kliyan dwe fè."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'An atant'
        REDIRECTED = 'redirected', 'Redireksyone bay gatway'
        COMPLETED = 'completed', 'Konplete'
        FAILED = 'failed', 'Echwe'

    class Gateway(models.TextChoices):
        MONCASH = 'moncash', 'MonCash (Digicel)'
        NATCASH = 'natcash', 'NatCash (Natcom)'

    reference = models.CharField(max_length=64, unique=True, default=lambda: f'CMD-{uuid.uuid4().hex[:12].upper()}')
    gateway = models.CharField(max_length=20, choices=Gateway.choices)
    amount = models.PositiveIntegerField(help_text='Montan an Goud (HTG), antye')
    phone = models.CharField(max_length=20, blank=True)
    customer_name = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    gateway_token = models.CharField(max_length=255, blank=True)
    transaction_id = models.CharField(max_length=64, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.reference} - {self.get_gateway_display()} - {self.amount} HTG - {self.status}'
