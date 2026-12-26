"""Package a local atlas and its media for password-protected reading."""
from base64 import b64encode
from getpass import getpass
from hashlib import pbkdf2_hmac
from html import escape
import json
import mimetypes
import os
from pathlib import Path
import re
import sys

ROUNDS = 600_000
IDENTIFIER = re.compile(r'(?<!\d)\d{3}[.\s-]?\d{2}[.\s-]?\d{4}(?!\d)')


def redact(value):
    if isinstance(value, dict):
        return {redact(k): redact(v) for k,v in value.items()}
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str):
        return IDENTIFIER.sub('[SSN redacted]', value)
    if isinstance(value, int) and IDENTIFIER.fullmatch(str(value)):
        return '[SSN redacted]'
    return value


def password():
    secret = os.environ.get('ATLAS_SITE_PASSWORD')
    if secret is None:
        if not sys.stdin.isatty():
            raise ValueError('Set ATLAS_SITE_PASSWORD or use an interactive terminal')
        secret = getpass('Website password: ')
        if secret != getpass('Repeat password: '):
            raise ValueError('Passwords differ')
    if len(secret) < 8:
        raise ValueError('Choose at least eight characters')
    return secret


def lock(html, output, family, secret, files=()):
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        raise ValueError('Install cryptography to export a website') from None
    salt = os.urandom(16)
    cipher = AESGCM(pbkdf2_hmac('sha256', secret.encode(), salt, ROUNDS, 32))

    def seal(value, label):
        nonce = os.urandom(12)
        raw = json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()
        return b64encode(nonce + cipher.encrypt(nonce, raw, label.encode())).decode()

    layers = {}
    for name in ('jurisdictions', 'worldHistory'):
        prefix, rest = html.split(f'id="{name}" type="application/json">', 1)
        text, tail = rest.split('</script>', 1)
        layers[name] = json.loads(text)
        html = prefix + f'id="{name}" type="application/json">[]</script>' + tail
    prefix, rest = html.split('const geography=', 1)
    geometry, tail = rest.split('; // end geography', 1)
    layers['geography'] = json.loads(geometry)
    html = prefix+'const geography={}; // end geography'+tail
    assets = {}
    for file in files:
        mime = mimetypes.guess_type(file.name)[0] or 'application/octet-stream'
        assets['media/'+file.name] = [mime, b64encode(file.read_bytes()).decode()]
    html = html.replace("img-src 'self' file:", "img-src 'self' blob:").replace(
        "frame-src 'self' file:", "frame-src 'self' blob:").replace(
        "script-src 'unsafe-inline'", "script-src 'unsafe-inline' 'self' file:")
    template = (Path(__file__).parents[1]/'assets/lock.html').read_text(encoding='utf8')
    payload = [ROUNDS, b64encode(salt).decode(), seal([html, assets], 'atlas')]
    output.with_name('boundaries.js').write_text('window.receiveAtlasMap("'+seal(layers,'map')+'");', encoding='ascii')
    output.write_text(template.replace('%%PACKAGE%%', json.dumps(payload)).replace(
        '%%FAMILY%%', escape(redact(family))), encoding='utf8')
