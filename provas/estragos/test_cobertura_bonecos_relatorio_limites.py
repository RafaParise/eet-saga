"""Prova do estrago na linha 351: relatorio agrupa CORPO pelo corpo (x[1]), nao pelas letras do boneco (x[2])."""
import unittest
import cobertura_bonecos as c


class TestRelatorioAgrupaCorpoPeloCorpo(unittest.TestCase):
    def test_relatorio_grupa_corpo_por_corpo_nao_pelas_letras(self):
        r = {
            "corpos": 1,
            "alturas": 1,
            "bonecos": 0,
            "conferidos": 0,
            "sem letras": {},
            "itens": {},
            "quem": {},
            "iguais": {},
            "fora": {},
        }
        explicado = [("CORPO", "6000", "C0MB1", "A1", "original")]
        txt = c.relatorio(r, [], explicado)
        esperado = (
            "1 corpos com equipamento em 1 alturas, 0 bonecos de item, 0 arquivos exigidos.\n"
            "Sem motivo: 0 (nada); com motivo: 1.\n"
            "\n"
            "\n"
            "Com motivo:\n"
            "\n"
            "| O quê | Boneco (ou corpo) | Achados | Motivo |\n"
            "|---|---|---|---|\n"
            "| CORPO | 6000 | 1 | original |\n"
            "\n"
            "Itens que se vestem ou empunham e não têm letras de boneco: nenhum\n"
            "Alturas que repetem os bonecos de outra, byte a byte: nenhuma\n"
            "Corpos que o motor desenha sem equipamento (fora da conta): "
        )
        self.assertEqual(txt, esperado)


if __name__ == "__main__":
    unittest.main()
