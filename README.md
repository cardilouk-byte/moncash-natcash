# Django MonCash + NatCash

Aplikasyon peman Django pou Ayiti: API MonCash (Digicel) ak NatCash (Natcom),
konplètman konfigure nan dosye `.env`.

## Enstale

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Kredansyèl

- MonCash: CLIENT_ID / CLIENT_SECRET soti nan pòtal MonCash Business
  (https://moncashdfs.com/business). Sandbox la mache touswit;
  pou pwodiksyon mete MONCASH_MODE=live apre Digicel te aktive kont ou.
- NatCash: MERCHANT_ID, API_KEY, API_SECRET soti nan Natcom (kont machan).
  Si chemen API yo diferan, ajiste NATCASH_PATHS nan payments/gateways/natcash.py.

## Kouman li mache

1. Kliyan an chwazi MonCash oswa NatCash sou paj akèy la (/).
2. Aplikasyon an kreye peman an pa API a epi redireksyone kliyan an sou
   paj sekirite ofisyèl la (telefòn + PIN).
3. Nan retou (/moncash/return/, /natcash/return/) aplikasyon an verifye
   estati reyèl la pa API a. NatCash gen webhook /natcash/callback/ ak
   verifikasyon siyinatè HMAC.
4. Tout peman nan /admin/ ak API estati /api/status/<ref>/.
