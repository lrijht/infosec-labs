import unittest

from primes import (
    SAMPLE_MESSAGE,
    decrypt,
    encrypt,
    generate_keys,
    generate_prime,
    is_prime,
    mod_inverse,
)


def is_prime_by_division(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


class IsPrimeTest(unittest.TestCase):
    def test_primes(self):
        for n in (2, 3, 97, 7919, 2**61 - 1):
            self.assertTrue(is_prime(n), n)

    def test_composites(self):
        for n in (1, 4, 91, 7917, 2**61 + 1):
            self.assertFalse(is_prime(n), n)


class GeneratePrimeTest(unittest.TestCase):
    def test_digits(self):
        for digits in (10, 20, 50):
            p, checked = generate_prime(digits)
            self.assertEqual(len(str(p)), digits)
            self.assertTrue(is_prime(p))
            self.assertGreaterEqual(checked, 1)

    def test_prime_by_division(self):
        p, _ = generate_prime(10)
        self.assertTrue(is_prime_by_division(p), p)


class ModInverseTest(unittest.TestCase):
    def test_known_value(self):
        self.assertEqual(mod_inverse(17, 3120), 2753)

    def test_no_inverse(self):
        with self.assertRaises(ValueError):
            mod_inverse(6, 9)


class GenerateKeysTest(unittest.TestCase):
    def test_keys(self):
        for p, q in ((1000000007, 1000000009), (2**61 - 1, 2**89 - 1)):
            phi, (e, n), (d, _) = generate_keys(p, q)
            self.assertEqual(n, p * q)
            self.assertEqual(e * d % phi, 1)
            c = encrypt(SAMPLE_MESSAGE, (e, n))
            self.assertEqual(decrypt(c, (d, n)), SAMPLE_MESSAGE)


if __name__ == "__main__":
    unittest.main()
