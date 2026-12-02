"""
Entegrasyon API MonCash (Digicel Ayiti).

Dokimantasyon ofisyèl:
https://sandbox.moncashbutton.digicelgroup.com/Moncash-business/resources/doc/RestAPI_MonCash_doc.pdf

1) OAuth2 : POST {host}/Api/oauth/token  (grant_type=client_credentials, Basic auth)
2) Kreye peman : POST {host}/Api/v1/CreatePayment  {amount, orderId}
3) Redireksyone kliyan an : {host}/Payment/Redirect?token={payment_token}
4) Verifye estati : POST {host}/Api/v1/GetPaymentStatus  {orderId}
Sandbox  : https://sandbox.moncashbutton.digicelgroup.com
Pwodiksyon: https://moncashbutton.digicelgroup.com
"""
import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

HOSTS = {
    'sandbox': 'https://sandbox.moncashbutton.digicelgroup.com',
    'live': 'https://moncashbutton.digicelgroup.com',
}


class MonCashError(Exception):
    pass


class MonCashGateway:
    def __init__(self):
        cfg = settings.MONCASH
        self.mode = cfg['MODE'] if cfg['MODE'] in HOSTS else 'sandbox'
        self.host = HOSTS[self.mode]
        self.client_id = cfg['CLIENT_ID']
        self.client_secret = cfg['CLIENT_SECRET']
        self._token = None

    # --- OAuth2 -------------------------------------------------------
    def _get_token(self) -> str:
        if self._token:
            return self._token
        url = f'{self.host}/Api/oauth/token'
        resp = requests.post(
            url,
            data={'grant_type': 'client_credentials'},
            auth=(self.client_id, self.client_secret),
            headers={'Accept': 'application/json'},
            timeout=30,
        )
        if resp.status_code != 200:
            raise MonCashError(f'OAuth MonCash echwe ({resp.status_code}): {resp.text[:300]}')
        self._token = resp.json()['access_token']
        return self._token

    # --- Kreye peman ----------------------------------------------------
    def create_payment(self, amount: int, order_id: str) -> dict:
        """Kreye yon peman epi retounen {'redirect_url', 'payment_token'}."""
        url = f'{self.host}/Api/v1/CreatePayment'
        resp = requests.post(
            url,
            json={'amount': int(amount), 'orderId': str(order_id)},
            headers={
                'Authorization': f'Bearer {self._get_token()}',
                'Accept': 'application/json',
                'Content-Type': 'application/json',
            },
            timeout=30,
        )
        if resp.status_code != 200:
            raise MonCashError(f'CreatePayment echwe ({resp.status_code}): {resp.text[:300]}')
        data = resp.json()
        token = data['payment_token']['token']
        redirect_url = f'{self.host}/Payment/Redirect?token={token}'
        return {'redirect_url': redirect_url, 'payment_token': token, 'raw': data}

    # --- Verifye estati --------------------------------------------------
    def get_payment_status(self, order_id: str) -> dict:
        url = f'{self.host}/Api/v1/GetPaymentStatus'
        resp = requests.post(
            url,
            json={'orderId': str(order_id)},
            headers={
                'Authorization': f'Bearer {self._get_token()}',
                'Accept': 'application/json',
                'Content-Type': 'application/json',
            },
            timeout=30,
        )
        if resp.status_code != 200:
            raise MonCashError(f'GetPaymentStatus echwe ({resp.status_code}): {resp.text[:300]}')
        return resp.json()
