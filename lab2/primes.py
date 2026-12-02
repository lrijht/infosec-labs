import secrets

FERMAT_ROUNDS = 20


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
