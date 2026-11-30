import math
import secrets
import sys
from pathlib import Path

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


def block_sizes(n):
    # A plain block must stay below n, a cipher block can take every bit of n.
    plain_size = (n.bit_length() - 1) // 8
    cipher_size = (n.bit_length() + 7) // 8
    return plain_size, cipher_size


def encrypt_file(source, target, public_key):
    e, n = public_key
    plain_size, cipher_size = block_sizes(n)
    data = Path(source).read_bytes()
    with open(target, "wb") as out:
        out.write(len(data).to_bytes(LENGTH_FIELD_SIZE, "big"))
        for i in range(0, len(data), plain_size):
            block = data[i : i + plain_size].ljust(plain_size, b"\0")
            m = int.from_bytes(block, "big")
            c = pow(m, e, n)
            out.write(c.to_bytes(cipher_size, "big"))


def decrypt_file(source, target, private_key):
    d, n = private_key
    plain_size, cipher_size = block_sizes(n)
    raw = Path(source).read_bytes()
    length = int.from_bytes(raw[:LENGTH_FIELD_SIZE], "big")
    result = bytearray()
    for i in range(LENGTH_FIELD_SIZE, len(raw), cipher_size):
        c = int.from_bytes(raw[i : i + cipher_size], "big")
        m = pow(c, d, n)
        result += m.to_bytes(plain_size, "big")
    Path(target).write_bytes(result[:length])


def ask_key_bits():
    text = input(f"Довжина бази ключа в бітах (не менше {MIN_KEY_BITS}): ")
    if not text.isdigit() or int(text) < MIN_KEY_BITS:
        sys.exit(f"Помилка: потрібне ціле число не менше {MIN_KEY_BITS}")
    return int(text)


def main():
    bits = ask_key_bits()
    p, q, phi, public_key, private_key = generate_keys(bits)
    e, n = public_key
    d = private_key[0]
    print(f"p = {p}")
    print(f"q = {q}")
    print(f"n = p * q = {n}")
    print(f"phi(n) = (p - 1) * (q - 1) = {phi}")
    print(f"Відкритий ключ (e, n): e = {e}, n = {n}")
    print(f"Закритий ключ (d, n): d = {d}, n = {n}")
    print(f"Перевірка: e * d mod phi(n) = {e * d % phi}")

    source = input("Файл для шифрування: ")
    if not Path(source).is_file():
        sys.exit(f"Помилка: файл {source} не знайдено")
    encrypted = input("Файл для запису зашифрованих даних: ")
    decrypted = input("Файл для запису розшифрованих даних: ")

    encrypt_file(source, encrypted, public_key)
    print(f"Файл зашифровано: {encrypted}")
    decrypt_file(encrypted, decrypted, private_key)
    print(f"Файл розшифровано: {decrypted}")

    if Path(source).read_bytes() == Path(decrypted).read_bytes():
        print("Перевірка пройдена: розшифрований файл збігається з вихідним")
    else:
        sys.exit("Перевірка не пройдена: розшифрований файл відрізняється від вихідного")


if __name__ == "__main__":
    main()
