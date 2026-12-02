from django import forms
from .models import Payment


class CheckoutForm(forms.Form):
    GATEWAYS = [
        ('moncash', 'MonCash (Digicel)'),
        ('natcash', 'NatCash (Natcom)'),
    ]
    gateway = forms.ChoiceField(choices=GATEWAYS, label='Metòd peman')
    amount = forms.IntegerField(min_value=1, label='Montan (HTG)')
    customer_name = forms.CharField(max_length=120, label='Non konplè')
    phone = forms.CharField(max_length=20, label='Telefòn (opsyonèl)', required=False)
