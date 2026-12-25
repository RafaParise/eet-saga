import collections
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_trono as P  # noqa: E402


class Testes(unittest.TestCase):
    def test_precisa_dos_recrutaveis_e_da_area(self):
        def foto(area):
            return {"area": area, "ouro": 1, "itens": collections.Counter(), "baus": {}, "fichas": {}, "bolsas": {"BAG01.STO": 1}}
        ruim = P.comparar({"antes": foto("BG2600"), "trono": foto("BG2600")})
        self.assertEqual(len(ruim), 1 + len(P.RECRUTAS))


if __name__ == "__main__":
    unittest.main()


def test_ganhos_do_original_nao_sao_perda():
    assert P.GANHOS.fullmatch("Minsc: xp 810000 -> 2500000")
    assert not P.GANHOS.fullmatch("Minsc: xp 2500000 -> 810000")
    assert P.GANHOS.fullmatch("HaerDalis: efeitos: +{(233, 2, 'HAERPROF'): 2} -{}")
    assert not P.GANHOS.fullmatch("HaerDalis: efeitos: +{} -{(233, 2, 'HAERPROF'): 2}")
