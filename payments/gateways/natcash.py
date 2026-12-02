"""
Entegrasyon NatCash (Natcom Ayiti).

NatCash gen yon API machan, men kredansyèl ak URL egzat yo ba ou pa Natcom
lè w siyen kontra machan NatCash (kont biznis). Konfigirasyon tout anba
nan dosye .env la, kidonk pa gen anyen kòd pou w chanje lè ou resevwa yo:
    NATCASH_BASE_URL, NATCASH_MERCHANT_ID, NATCASH_API_KEY, NATCASH_API_SECRET

Modèl komen pou API machan NatCash (ajiste NATCASH_PATHS si bezwen):
    POST {BASE_URL}/oauth/token                -> token (client_credentials)
    POST {BASE_URL}/v1/payments                -> kreye peman
    GET  {BASE_URL}/v1/payments/{reference}    -> estati peman
"""
import hashlib
import hmac
import logging
import time
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

NATCASH_PATHS = {
    'token': '/oauth/token',
    'create_payment': '/v1/payments',
    'payment_status': '/v1/payments/{reference}',
}


class NatCashError(Exception):
    pass


class NatCashGateway:
    def __init__(self):
        cfg = settings.NATCASH
        self.base_url = cfg['BASE_URL'].rstrip('/')
        self.merchant_id = cfg['MERCHANT_ID']
        self.api_key = cfg['API_KEY']
        self.api_secret = cfg['API_SECRET']
        self._token = None
        self._token_exp = 0

    def _sign(self, payload: str) -> str:
        return hmac.new(self.api_secret.encode(), payload.encode(), hashlib.sha256).hexdigest()

    def _get_token(self) -> str:
        if self._token and time.time() < self._token_exp:
            return self._token
        resp = requests.post(
            f'{self.base_url}{NATCASH_PATHS["token"]}',
            data={'grant_type': 'client_credentials', 'client_id': self.api_key, 'client_secret': self.api_secret},
            headers={'Accept': 'application/json'}, timeout=30)
        if resp.status_code != 200:
            raise NatCashError(f'OAuth NatCash echwe ({resp.status_code}): {resp.text[:300]}')
        data = resp.json()
        self._token = data['access_token']
        self._token_exp = time.time() + int(data.get('expires_in', 300)) - 30
        return self._token

    def create_payment(self, amount: int, order_id: str, phone: str = '') -> dict:
        """Kreye peman NatCash. Amount an HTG."""
        url = f'{self.base_url}{NATCASH_PATHS["create_payment"]}'
        body = {
            'merchantId': self.merchant_id,
            'orderId': str(order_id),
            'amount': int(amount),
            'currency': 'HTG',
            'phone': phone,
            'callbackUrl': f'{settings.SITE_URL}/natcash/callback/',
        }
        signature = self._sign(f'{order_id}|{amount}|{self.merchant_id}')
        resp = requests.post(
            url,
            json=body,
            headers={
                'Authorization': f'Bearer {self._get_token()}',
                'X-Signature': signature,
                'Accept': 'application/json',
                'Content-Type': 'application/json',
            },
            timeout=30)
        if resp.status_code not in (200, 201):
            raise NatCashError(f'CreatePayment NatCash echwe ({resp.status_code}): {resp.text[:300]}')
        data = resp.json()
        return {'redirect_url': data.get('redirectUrl', ''), 'payment_token': data.get('token', ''), 'raw': data}

    def get_payment_status(self, order_id: str) -> dict:
        path = NATCASH_PATHS['payment_status'].format(reference=order_id)
        resp = requests.get(
            f'{self.base_url}{path}',
            headers={'Authorization': f'Bearer {self._get_token()}', 'Accept': 'application/json'},
            timeout=30)
        if resp.status_code != 200:
            raise NatCashError(f'Status NatCash echwe ({resp.status_code}): {resp.text[:300]}')
        return resp.json()

    def verify_callback_signature(self, raw_body: str, signature: str) -> bool:
        """Verifye si webhook la vini reyèlman soti NatCash."""
        expected = hmac.new(self.api_secret.encode(), raw_body.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature or '')
