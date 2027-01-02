import unittest

import cobertura_componentes as cc

PROVAS = {"a": {"baldur.ids", "x.itm"}, "b": {"baldur.ids", "y.spl"}, "c": {"baldur.ids"}}


class TestCruzarOrdenacao(unittest.TestCase):
    def test_ordena_provas_por_nome_quando_quantidade_igual(self):
        provas = {"b": {"x.itm"}, "a": {"y.itm"}}
        certas = {"a": True, "b": True}
        x = cc.cruzar([("MOD", 1, "nome", {"x.itm", "y.itm"})], provas, certas)[0]
        self.assertEqual(x["provas"], [("a", 1, True), ("b", 1, True)])


if __name__ == "__main__":
    unittest.main()
