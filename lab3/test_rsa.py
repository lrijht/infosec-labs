import os
import tempfile
import unittest
from pathlib import Path

from rsa import decrypt_file, encrypt_file, generate_keys, is_prime, mod_inverse


class IsPrimeTest(unittest.TestCase):
    def test_primes(self):
        for n in (2, 3, 5, 7, 11, 13, 97, 7919, 2**61 - 1):
            self.assertTrue(is_prime(n), n)

    def test_composites(self):
        for n in (0, 1, 4, 9, 15, 91, 7917, 2**61 + 1):
            self.assertFalse(is_prime(n), n)


class ModInverseTest(unittest.TestCase):
    def test_known_value(self):
        self.assertEqual(mod_inverse(17, 3120), 2753)

    def test_no_inverse(self):
        with self.assertRaises(ValueError):
            mod_inverse(6, 9)


class GenerateKeysTest(unittest.TestCase):
    def test_keys(self):
        for bits in (32, 64, 512):
            p, q, phi, (e, n), (d, _) = generate_keys(bits)
            self.assertTrue(is_prime(p) and is_prime(q))
            self.assertEqual(n, p * q)
            self.assertEqual(n.bit_length(), bits)
            self.assertEqual(e * d % phi, 1)
            self.assertEqual(pow(pow(42, e, n), d, n), 42)


class FileTest(unittest.TestCase):
    def test_round_trip(self):
        _, _, _, public_key, private_key = generate_keys(64)
        samples = [
            b"",
            b"A",
            b"\0\0abc",
            "Безпека інформаційних систем".encode(),
            os.urandom(1000),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp, "source.bin")
            encrypted = Path(tmp, "encrypted.bin")
            decrypted = Path(tmp, "decrypted.bin")
            for data in samples:
                source.write_bytes(data)
                encrypt_file(source, encrypted, public_key)
                decrypt_file(encrypted, decrypted, private_key)
                self.assertEqual(decrypted.read_bytes(), data)

    def test_text_is_hidden(self):
        _, _, _, public_key, _ = generate_keys(64)
        text = "Безпека інформаційних систем".encode()
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp, "source.txt")
            encrypted = Path(tmp, "encrypted.bin")
            source.write_bytes(text)
            encrypt_file(source, encrypted, public_key)
            self.assertNotIn(text, encrypted.read_bytes())


if __name__ == "__main__":
    unittest.main()
