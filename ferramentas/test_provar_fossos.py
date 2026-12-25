import collections
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_fossos as P  # noqa: E402


def foto(area, itens, ouro=10):
    return {"area": area, "ouro": ouro, "itens": collections.Counter(itens), "baus": {}, "fichas": {}, "bolsas": {"BAG01.STO": 1}}


class Testes(unittest.TestCase):
    LOG = "UVREF responde x leve-nos a Fortaleza da Vela"

    def test_so_o_anel_escravo_pode_sumir(self):
        d = {"antes": foto("OH9310", ["bprng1", "sw1h01"]), "chegada": foto("BG2600", ["sw1h01"])}
        self.assertEqual(P.comparar(d, self.LOG), [])
        d["chegada"] = foto("OH9310", [], 5)
        self.assertEqual(len(P.comparar(d, "")), 4)  # area, item, ouro e resposta

    def test_bolsa_e_total_de_abates(self):
        a, d = foto("OH9310", []), foto("BG2600", [])
        a["bolsas"], d["bolsas"] = {"BAG01.STO": {"potn52": 3}}, {"BAG01.STO": {"potn52": 2}}
        self.assertEqual(len(P.comparar({"antes": a, "chegada": d}, self.LOG)), 1)

    def test_a_resposta_certa_e_a_primeira_escolha(self):
        self.assertIn("uvAcha = {'Fortaleza da Vela'}", P.lua())


if __name__ == "__main__":
    unittest.main()
