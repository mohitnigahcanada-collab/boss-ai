import unittest

def is_prime(n: int) -> bool:
    if n <= 1:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    max_divisor = int(n**0.5) + 1
    for d in range(3, max_divisor, 2):
        if n % d == 0:
            return False
    return True

class TestIsPrimeFunction(unittest.TestCase):

    def test_small_primes(self):
        self.assertTrue(is_prime(2))
        self.assertTrue(is_prime(3))
        self.assertTrue(is_prime(5))
        self.assertTrue(is_prime(7))

    def test_small_non_primes(self):
        self.assertFalse(is_prime(1))
        self.assertFalse(is_prime(4))
        self.assertFalse(is_prime(6))
        self.assertFalse(is_prime(8))

    def test_larger_primes(self):
        self.assertTrue(is_prime(23))
        self.assertTrue(is_prime(37))
        self.assertTrue(is_prime(53))

    def test_larger_non_primes(self):
        self.assertFalse(is_prime(24))
        self.assertFalse(is_prime(38))
        self.assertFalse(is_prime(55))

if __name__ == '__main__':
    unittest.main()