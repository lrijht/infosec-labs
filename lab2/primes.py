import secrets

FERMAT_ROUNDS = 20
PUBLIC_EXPONENT = 65537


def is_prime(n):
    if n < 4:
        return n in (2, 3)
    if n % 2 == 0:
        return False
    for _ in range(FERMAT_ROUNDS):
        # Bases 1 and n - 1 pass the test for any odd n, so they are skipped.
        a = 2 + secrets.randbelow(n - 3)
        if pow(a, n - 1, n) != 1:
            return False
    return True


def generate_prime(digits):
    low = 10 ** (digits - 1)
    checked = 0
    while True:
        # 10**digits - 1 is already odd, so | 1 never adds an extra digit.
        candidate = (low + secrets.randbelow(9 * low)) | 1
        checked += 1
        if is_prime(candidate):
            return candidate, checked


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


def generate_keys(p, q):
    n = p * q
    phi = (p - 1) * (q - 1)
    d = mod_inverse(PUBLIC_EXPONENT, phi)
    return phi, (PUBLIC_EXPONENT, n), (d, n)


def encrypt(m, public_key):
    e, n = public_key
    return pow(m, e, n)


def decrypt(c, private_key):
    d, n = private_key
    return pow(c, d, n)
