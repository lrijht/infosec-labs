import math
import secrets

PUBLIC_EXPONENT = 65537
MIN_KEY_BITS = 32
LENGTH_FIELD_SIZE = 8


def is_prime(n, rounds=20):
    if n < 4:
        return n in (2, 3)
    if n % 2 == 0:
        return False
    for _ in range(rounds):
        a = 2 + secrets.randbelow(n - 3)
        if pow(a, n - 1, n) != 1:
            return False
    return True


def generate_prime(bits):
    while True:
        candidate = secrets.randbits(bits) | (1 << (bits - 1)) | 1
        if is_prime(candidate):
            return candidate


def mod_inverse(a, m):
    old_r, r = a, m
    old_x, x = 1, 0
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_x, x = x, old_x - q * x
    if old_r != 1:
        raise ValueError("inverse does not exist: gcd(a, m) != 1")
    return old_x % m


def generate_keys(bits):
    while True:
        p = generate_prime(bits // 2)
        q = generate_prime(bits - bits // 2)
        n = p * q
        phi = (p - 1) * (q - 1)
        if p != q and n.bit_length() == bits and math.gcd(PUBLIC_EXPONENT, phi) == 1:
            d = mod_inverse(PUBLIC_EXPONENT, phi)
            return p, q, phi, (PUBLIC_EXPONENT, n), (d, n)
