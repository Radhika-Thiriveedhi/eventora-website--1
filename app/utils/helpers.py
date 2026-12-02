import random
import string
import re
from datetime import datetime


def generate_booking_ref():
    chars = string.ascii_uppercase + string.digits
    return 'EVT-' + ''.join(random.choices(chars, k=8))


def generate_invitation_code():
    return 'INV-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))


def slugify(text):
    s = text.lower()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'[-\s]+', '-', s)
    return s.strip('-')
