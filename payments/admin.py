from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('reference', 'gateway', 'amount', 'status', 'transaction_id', 'created_at')
    list_filter = ('gateway', 'status')
    search_fields = ('reference', 'customer_name', 'phone', 'transaction_id')
    readonly_fields = ('reference', 'gateway', 'amount', 'phone', 'customer_name',
                       'status', 'gateway_token', 'transaction_id', 'error_message', 'created_at', 'updated_at')
