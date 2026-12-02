import math
import secrets
import sys

FERMAT_ROUNDS = 20
PUBLIC_EXPONENT = 65537
MIN_DIGITS = 10
SAMPLE_MESSAGE = 12345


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


def ask_digits():
    text = input(f"Кількість десяткових знаків простого числа (не менше {MIN_DIGITS}): ")
    if not text.isdecimal() or int(text) < MIN_DIGITS:
        sys.exit(f"Помилка: потрібне ціле число не менше {MIN_DIGITS}")
    return int(text)


def main():
    digits = ask_digits()
    while True:
        p, checked = generate_prime(digits)
        print(f"p знайдено, перевірено кандидатів: {checked}")
        q, checked = generate_prime(digits)
        print(f"q знайдено, перевірено кандидатів: {checked}")
        if p != q and math.gcd(PUBLIC_EXPONENT, (p - 1) * (q - 1)) == 1:
            break
        print("p = q або НСД(e, phi(n)) != 1, генеруємо p і q заново")

    phi, public_key, private_key = generate_keys(p, q)
    e, n = public_key
    d = private_key[0]
    print(f"p = {p} ({len(str(p))} знаків)")
    print(f"q = {q} ({len(str(q))} знаків)")
    print(f"n = p * q = {n}")
    print(f"phi(n) = (p - 1) * (q - 1) = {phi}")
    print(f"Відкритий ключ (e, n): e = {e}, n = {n}")
    print(f"Закритий ключ (d, n): d = {d}, n = {n}")
    print(f"Перевірка: e * d mod phi(n) = {e * d % phi}")

    c = encrypt(SAMPLE_MESSAGE, public_key)
    m = decrypt(c, private_key)
    print(f"Повідомлення m = {SAMPLE_MESSAGE}")
    print(f"Шифротекст c = m^e mod n = {c}")
    print(f"Розшифровано c^d mod n = {m}")
    if m == SAMPLE_MESSAGE:
        print("Перевірка пройдена: розшифроване число збігається з вихідним")
    else:
        sys.exit("Перевірка не пройдена: розшифроване число відрізняється від вихідного")


if __name__ == "__main__":
    main()
