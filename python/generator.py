"""Tekrarlanabilir rastgele polinom üreteci.

C++ ile aynı tohumdan (seed) BİREBİR aynı polinomlar üretilsin diye
`random` modülü yerine C++ tarafındaki 64-bit LCG aynen uygulanır.
Python tamsayıları sınırsız büyüdüğü için mod 2^64 işlemi elle (maske ile) yapılır;
C++'ta ise unsigned taşma bunu kendiliğinden yapar.
"""

from polynomial import Polynomial

_MASK64 = (1 << 64) - 1
_A = 6364136223846793005
_C = 1442695040888963407


class PolynomialGenerator:
    __slots__ = ("_state",)

    def __init__(self, seed: int) -> None:
        self._state = seed & _MASK64

    def _next(self) -> int:
        self._state = (self._state * _A + _C) & _MASK64
        return self._state

    def _next_coeff(self) -> int:
        return ((self._next() >> 33) % 19) - 9  # [-9, 9]

    def generate(self, degree: int) -> Polynomial:
        """Derecesi tam olarak `degree` olan, katsayıları [-9, 9] aralığında bir polinom."""
        coeffs = [self._next_coeff() for _ in range(degree + 1)]
        if coeffs[-1] == 0:
            coeffs[-1] = 1  # derece tam `degree` olsun
        return Polynomial(coeffs)
