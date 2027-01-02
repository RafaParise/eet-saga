import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fichas_wiki as W  # noqa: E402


def make_d(a, b):
    """Cria bytes com valores a, b no offset 0x244 (dois uint16 little-endian)."""
    d = bytearray(0x248)
    d[0x244:0x248] = a.to_bytes(2, "little") + b.to_bytes(2, "little")
    return bytes(d)


class TestNomeKitMutantes(unittest.TestCase):
    def test_estrago_shift_16_vs_17(self):
        """Estrago 1: shift 16 -> 17 muda o valor de v.
        Entrada: a=1, b=0. Correto: v=0x10000. Estragado: v=0x20000.
        Com kit em 0x10000, correto acha o kit; estragado não acha."""
        kits = {0x10000: "BERSERKER"}
        d = make_d(1, 0)  # a=1, b=0 -> v = 1<<16 | 0 = 0x10000
        resultado = W.nome_kit(d, kits)
        self.assertEqual(resultado, "BERSERKER")

    def test_estrago_inverte_v_in_0_4000(self):
        """Estrago 2: 'v in (0, 0x4000)' -> 'v not in (0, 0x4000)'.
        Entrada: v=1 (a=0, b=1). Correto: v=1 não está em (0, 0x4000) -> retorna '?0x1'.
        Estragado: v=1 NÃO está em (0, 0x4000) é True -> retorna ''."""
        kits = {}
        d = make_d(0, 1)  # a=0, b=1 -> v = 0<<16 | 1 = 1
        resultado = W.nome_kit(d, kits)
        self.assertEqual(resultado, "?0x1")

    def test_estrago_generalist_not_in(self):
        """Estrago 3: 'GENERALIST in n.upper()' -> 'GENERALIST not in n.upper()'.
        Entrada: kit name 'BERSERKER_GENERALIST'. Correto: contém GENERALIST -> retorna ''.
        Estragado: NÃO contém GENERALIST é False -> retorna o nome do kit."""
        kits = {1: "BERSERKER_GENERALIST"}
        d = make_d(0, 1)  # v = 1
        resultado = W.nome_kit(d, kits)
        self.assertEqual(resultado, "")

    def test_estrago_true_not_in(self):
        """Estrago 4: 'TRUE in n.upper()' -> 'TRUE not in n.upper()'.
        Entrada: kit name 'TRUECLASS'. Correto: contém TRUE -> retorna ''.
        Estragado: NÃO contém TRUE é False -> retorna o nome do kit."""
        kits = {1: "TRUECLASS"}
        d = make_d(0, 1)  # v = 1
        resultado = W.nome_kit(d, kits)
        self.assertEqual(resultado, "")


if __name__ == "__main__":
    unittest.main()
