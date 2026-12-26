"""Read synthetic exports independently of the browser."""
from base64 import b64decode
from hashlib import pbkdf2_hmac
import json
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def unlock(page, password='Fixture-Test-Only'):
    iterations,salt,raw=json.loads(page.split('id="package" type="application/json">')[1].split('</script>')[0])
    key=pbkdf2_hmac('sha256',password.encode(),b64decode(salt),iterations,32)
    data=b64decode(raw)
    return json.loads(AESGCM(key).decrypt(data[:12],data[12:],b'atlas'))
