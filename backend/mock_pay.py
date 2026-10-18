import json
import sys

import requests

from billing.gateway import sign


def main():
    token = sys.argv[1]
    payload = json.dumps({'session_token': token}).encode()
    response = requests.post(
        'http://127.0.0.1:8000/api/billing/mock-webhook/',
        data=payload,
        headers={'X-Signature': sign(payload), 'Content-Type': 'application/json'},
    )
    print(response.status_code, response.text)


if __name__ == '__main__':
    import os
    import django

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    django.setup()
    main()