import base64
from datetime import datetime
import requests
from django.conf import settings


def format_phone(phone):
    phone = phone.strip().replace(' ', '').replace('+', '')
    if phone.startswith('0'):
        return '254' + phone[1:]
    if phone.startswith('7') or phone.startswith('1'):
        return '254' + phone
    return phone


def get_access_token():
    key = (settings.MPESA_CONSUMER_KEY or '').strip()
    secret = (settings.MPESA_CONSUMER_SECRET or '').strip()
    if not key or not secret or 'paste_' in key:
        raise ValueError("M-Pesa keys are empty or still placeholders!")

    tok = base64.b64encode(f"{key}:{secret}".encode()).decode()
    url = 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'
    res = requests.get(url, headers={'Authorization': f'Basic {tok}'}, timeout=15)
    if not res.ok:
        raise ValueError(f"Safaricom rejected keys ({res.status_code}): {res.text}")
    return res.json().get('access_token')

def _password_and_timestamp():
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    raw = f"{settings.MPESA_SHORTCODE}{settings.MPESA_PASSKEY}{timestamp}"
    password = base64.b64encode(raw.encode()).decode()
    return password, timestamp


def initiate_stk_push(phone, amount, account_ref, description):
    token = get_access_token()
    password, timestamp = _password_and_timestamp()
    formatted_phone = format_phone(phone)

    url = 'https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest'
    headers = {'Authorization': f'Bearer {token}'}
    payload = {
        'BusinessShortCode': settings.MPESA_SHORTCODE,
        'Password': password,
        'Timestamp': timestamp,
        'TransactionType': 'CustomerPayBillOnline',
        'Amount': int(amount),
        'PartyA': formatted_phone,
        'PartyB': settings.MPESA_SHORTCODE,
        'PhoneNumber': formatted_phone,
        'CallBackURL': settings.MPESA_CALLBACK_URL,
        'AccountReference': account_ref[:12],
        'TransactionDesc': description[:20],
    }
    res = requests.post(url, json=payload, headers=headers, timeout=20)
    return res.json()


def query_stk_status(checkout_request_id):
    token = get_access_token()
    password, timestamp = _password_and_timestamp()

    url = 'https://sandbox.safaricom.co.ke/mpesa/stkpushquery/v1/query'
    headers = {'Authorization': f'Bearer {token}'}
    payload = {
        'BusinessShortCode': settings.MPESA_SHORTCODE,
        'Password': password,
        'Timestamp': timestamp,
        'CheckoutRequestID': checkout_request_id,
    }
    res = requests.post(url, json=payload, headers=headers, timeout=15)
    return res.json()