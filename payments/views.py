import json
import logging

from django.conf import settings
from django.http import HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .forms import CheckoutForm
from .gateways.moncash import MonCashError, MonCashGateway
from .gateways.natcash import NatCashError, NatCashGateway
from .models import Payment

logger = logging.getLogger(__name__)


def home(request):
    """Paj debout: fòmilè peman an."""
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            payment = Payment.objects.create(
                gateway=form.cleaned_data['gateway'],
                amount=form.cleaned_data['amount'],
                customer_name=form.cleaned_data['customer_name'],
                phone=form.cleaned_data['phone'],
            )
            return redirect('start_payment', ref=payment.reference)
    else:
        form = CheckoutForm()
    return render(request, 'payments/checkout.html', {'form': form})


def start_payment(request, ref):
    """Kreye peman an bay gatway ki seleksyone a epi redireksyone kliyan an."""
    payment = get_object_or_404(Payment, reference=ref)
    try:
        if payment.gateway == Payment.Gateway.MONCASH:
            result = MonCashGateway().create_payment(payment.amount, payment.reference)
        else:
            result = NatCashGateway().create_payment(payment.amount, payment.reference, payment.phone)
    except (MonCashError, NatCashError) as exc:
        logger.exception('Kreyasyon peman echwe')
        payment.status = Payment.Status.FAILED
        payment.error_message = str(exc)
        payment.save()
        return render(request, 'payments/failed.html', {'payment': payment}, status=502)

    payment.gateway_token = result.get('payment_token', '')
    payment.status = Payment.Status.REDIRECTED
    payment.save()
    return redirect(result['redirect_url'])


def moncash_return(request):
    """Kliyan an tounen soti MonCash: nou verifye estati reyèl la pa API a."""
    order_id = request.GET.get('orderId') or request.GET.get('token')
    if not order_id:
        return HttpResponseBadRequest('orderId manke')
    payment = Payment.objects.filter(reference=order_id).first()
    if not payment:
        return HttpResponseBadRequest('Peman enkoni')
    try:
        status_data = MonCashGateway().get_payment_status(payment.reference)
    except MonCashError as exc:
        logger.exception('Verifikasyon MonCash echwe')
        return render(request, 'payments/failed.html', {'payment': payment, 'error': str(exc)}, status=502)

    status = str(status_data.get('status', '')).upper()
    if status in ('SUCCESS', 'COMPLETED', 'PAID'):
        payment.status = Payment.Status.COMPLETED
    elif status in ('FAILED', 'ERROR', 'CANCELLED'):
        payment.status = Payment.Status.FAILED
    payment.transaction_id = str(status_data.get('transactionId', ''))
    payment.error_message = '' if payment.status == Payment.Status.COMPLETED else json.dumps(status_data)[:500]
    payment.save()
    template = 'payments/success.html' if payment.status == Payment.Status.COMPLETED else 'payments/failed.html'
    return render(request, template, {'payment': payment})


def natcash_return(request):
    """Menm bagay la pou NatCash."""
    ref = request.GET.get('orderId') or request.GET.get('reference')
    if not ref:
        return HttpResponseBadRequest('orderId manke')
    payment = Payment.objects.filter(reference=ref).first()
    if not payment:
        return HttpResponseBadRequest('Peman enkoni')
    try:
        status_data = NatCashGateway().get_payment_status(payment.reference)
    except NatCashError as exc:
        return render(request, 'payments/failed.html', {'payment': payment, 'error': str(exc)}, status=502)
    status = str(status_data.get('status', '')).upper()
    if status in ('SUCCESS', 'COMPLETED', 'PAID'):
        payment.status = Payment.Status.COMPLETED
    elif status in ('FAILED', 'ERROR', 'CANCELLED'):
        payment.status = Payment.Status.FAILED
    payment.transaction_id = str(status_data.get('transactionId', ''))
    payment.save()
    template = 'payments/success.html' if payment.status == Payment.Status.COMPLETED else 'payments/failed.html'
    return render(request, template, {'payment': payment})


@csrf_exempt
@require_POST
def natcash_callback(request):
    """Webhook NatCash: sèvi ak li kòm prèv final peman an (verifye siyinatè a)."""
    raw = request.body.decode('utf-8', 'replace')
    signature = request.headers.get('X-Signature', '')
    gw = NatCashGateway()
    if not gw.verify_callback_signature(raw, signature):
        logger.warning('Webhook NatCash ak siyinatè envalid')
        return HttpResponseBadRequest('Siyinatè envalid')
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return HttpResponseBadRequest('JSON envalid')
    payment = Payment.objects.filter(reference=data.get('orderId', '')).first()
    if payment:
        status = str(data.get('status', '')).upper()
        if status in ('SUCCESS', 'COMPLETED', 'PAID'):
            payment.status = Payment.Status.COMPLETED
        elif status in ('FAILED', 'ERROR', 'CANCELLED'):
            payment.status = Payment.Status.FAILED
        payment.transaction_id = str(data.get('transactionId', ''))
        payment.save()
    return JsonResponse({'received': True})


def payment_status_api(request, ref):
    """API piti pou verifye estati yon peman (JSON)."""
    payment = get_object_or_404(Payment, reference=ref)
    return JsonResponse({
        'reference': payment.reference,
        'gateway': payment.gateway,
        'amount': payment.amount,
        'status': payment.status,
        'transaction_id': payment.transaction_id,
    })
