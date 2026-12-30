"""Sem gerador: nome de arquivo, corte na proporcao do jogo e o pedido que nao leva nome de ninguem."""
import json
import unittest

from PIL import Image

import gerar_retratos as g


class Retratos(unittest.TestCase):
    def test_nome_de_arquivo(self):
        self.assertEqual(g.arquivo("Hindra Jae'llat, a Cruel"), "hindra-jae-llat-a-cruel")

    def test_corte_na_proporcao_do_jogo(self):
        w, h = g.encaixar(Image.new("RGB", (512, 768))).size
        self.assertAlmostEqual(w / h, 210 / 330, places=2)

    def test_estilo_veto_e_semente_do_item(self):
        c = g.comando({"pedido": "touro", "estilo": "de perto, {}", "fora": "juba", "semente": 42}, "x.png", 7)
        self.assertEqual((c[c.index("-p") + 1], c[c.index("-n") + 1], c[c.index("-s") + 1]), ("de perto, touro", g.FORA + ", juba", "42"))
        c = g.comando({"pedido": "touro"}, "x.png", 7)
        self.assertEqual((c[c.index("-p") + 1], c[c.index("-n") + 1], c[c.index("-s") + 1]), (g.ESTILO.format("touro"), g.FORA, "7"))

    def test_lista_da_amostra(self):
        itens = json.loads((g.Path(__file__).resolve().parent.parent / "docs/retratos-amostra.json").read_text(encoding="utf-8"))
        self.assertEqual({x["tipo"] for x in itens}, {"homem", "mulher", "anao", "elfa", "figurante", "criatura"})
        self.assertFalse([x for x in itens if x["nome"].split()[0].lower() in x["pedido"].lower()])


if __name__ == "__main__":
    unittest.main()
