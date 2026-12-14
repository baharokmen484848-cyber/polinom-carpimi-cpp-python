"""Doğruluk testleri (standart kütüphanedeki unittest ile).
C++ tarafındaki tests.cpp ile aynı durumları kapsar.

Çalıştırma:  python3 -m unittest -v   (python/ klasörü içinde)
"""

import unittest

from generator import PolynomialGenerator
from multiplier import FFTMultiplier, Multiplier, NaiveMultiplier, make_multiplier
from polynomial import Polynomial

ALGORITHMS: list[Multiplier] = [NaiveMultiplier(), FFTMultiplier()]


class TestMultiplication(unittest.TestCase):
    def test_hand_example(self):
        # (1 + 2x)(3 + 4x) = 3 + 10x + 8x^2
        for m in ALGORITHMS:
            with self.subTest(algorithm=m.name):
                r = m.multiply(Polynomial([1, 2]), Polynomial([3, 4]))
                self.assertEqual(r, Polynomial([3, 10, 8]))

    def test_negative_coefficients(self):
        # (x - 1)(x + 1) = x^2 - 1
        for m in ALGORITHMS:
            with self.subTest(algorithm=m.name):
                r = m.multiply(Polynomial([-1, 1]), Polynomial([1, 1]))
                self.assertEqual(r, Polynomial([-1, 0, 1]))

    def test_zero_and_one(self):
        p = Polynomial([5, -3, 2])
        for m in ALGORITHMS:
            with self.subTest(algorithm=m.name):
                self.assertTrue(m.multiply(p, Polynomial()).is_zero())
                self.assertEqual(m.multiply(p, Polynomial([1])), p)

    def test_random_naive_equals_fft(self):
        gen = PolynomialGenerator(2026)
        naive, fft = NaiveMultiplier(), FFTMultiplier()
        for degree in (0, 1, 2, 7, 31, 100, 255, 1000, 4097):
            with self.subTest(degree=degree):
                a, b = gen.generate(degree), gen.generate(degree)
                self.assertEqual(naive.multiply(a, b), fft.multiply(a, b))

    def test_different_degrees(self):
        gen = PolynomialGenerator(2026)
        a, b = gen.generate(10), gen.generate(300)
        r = FFTMultiplier().multiply(a, b)
        self.assertEqual(r, NaiveMultiplier().multiply(a, b))
        self.assertEqual(r.degree, 310)


class TestPolynomial(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(Polynomial([1, 2, 0, 0]).degree, 1)
        self.assertTrue(Polynomial([0, 0]).is_zero())
        self.assertTrue(Polynomial([]).is_zero())

    def test_str(self):
        self.assertEqual(str(Polynomial([3, 10, 8])), "3 + 10x + 8x^2")

    def test_generator_is_reproducible(self):
        self.assertEqual(PolynomialGenerator(42).generate(50), PolynomialGenerator(42).generate(50))


class TestDesign(unittest.TestCase):
    def test_abstract_base_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            Multiplier()  # type: ignore[abstract]

    def test_factory(self):
        self.assertIsInstance(make_multiplier("naive"), NaiveMultiplier)
        self.assertIsInstance(make_multiplier("fft"), FFTMultiplier)
        self.assertIsNone(make_multiplier("yok"))


if __name__ == "__main__":
    unittest.main()
