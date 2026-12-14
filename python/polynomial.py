"""Tamsayı katsayılı bir polinomu temsil eden değer sınıfı.

coeffs[i] -> x^i teriminin katsayısı (en düşük dereceden en yükseğe).
C++ tarafındaki Polynomial sınıfının Python karşılığıdır.
"""

from collections.abc import Iterable

MOD = 1_000_000_007


class Polynomial:
    # __slots__: her nesnede __dict__ oluşturulmaz, bellek tasarrufu sağlar
    __slots__ = ("_coeffs",)

    def __init__(self, coeffs: Iterable[int] = (0,)) -> None:
        self._coeffs: list[int] = list(coeffs)
        self._normalize()

    def _normalize(self) -> None:
        """Sondaki sıfır katsayıları siler; boş liste sıfır polinomu olur."""
        c = self._coeffs
        while len(c) > 1 and c[-1] == 0:
            c.pop()
        if not c:
            c.append(0)

    # --- Özellikler (property) ve "dunder" metotlar --------------------------
    @property
    def degree(self) -> int:
        return len(self._coeffs) - 1

    @property
    def coefficients(self) -> list[int]:
        return self._coeffs

    def is_zero(self) -> bool:
        return len(self._coeffs) == 1 and self._coeffs[0] == 0

    def __len__(self) -> int:
        return len(self._coeffs)

    def __getitem__(self, i: int) -> int:
        return self._coeffs[i]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Polynomial):
            return NotImplemented
        return self._coeffs == other._coeffs

    def __repr__(self) -> str:
        return f"Polynomial({self._coeffs!r})"

    def checksum(self) -> int:
        """sum((i+1) * c_i) mod 1_000_000_007 — C++ ile birebir aynı formül.

        Python'da % işlecinin sonucu negatif olmaz, bu yüzden C++'taki
        'negatifse MOD ekle' düzeltmesine gerek yoktur.
        """
        total = 0
        for i, c in enumerate(self._coeffs):
            total = (total + (c % MOD) * (i + 1)) % MOD
        return total

    def __str__(self) -> str:
        """Örn. '3 + 10x + 8x^2'"""
        if self.is_zero():
            return "0"
        parts: list[str] = []
        for i, c in enumerate(self._coeffs):
            if c == 0:
                continue
            if parts:
                parts.append(" - " if c < 0 else " + ")
            elif c < 0:
                parts.append("-")
            a = abs(c)
            term = str(a) if (a != 1 or i == 0) else ""
            if i >= 1:
                term += "x"
            if i >= 2:
                term += f"^{i}"
            parts.append(term)
        return "".join(parts)
