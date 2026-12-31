import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fichas_classes as f
import ler_livro as l

D = json.loads((f.RAIZ / "docs/fichas-classes.json").read_text(encoding="utf-8"))


class Fichas(unittest.TestCase):
    def test_as_fichas_escritas_nao_tem_defeito(self):
        self.assertEqual(f.defeitos(D), [])

    def test_reprova_sem_fonte_sem_conversao_e_nivel_errado(self):
        d = copy.deepcopy(D)
        p = d["classes"]["DIVINER"]["poderes"][0]
        p.update(fonte="", conversao="C99", nivel=41)
        r = " ".join(f.defeitos(d))
        for x in ("falta fonte", "C99 nao existe", "fora de 1 a 40"):
            self.assertIn(x, r)

    def test_toda_classe_tem_a_linha_do_baldurs_gate_3(self):
        d = copy.deepcopy(D)
        del d["classes"]["KENSAI"]["bg3"]
        d["classes"]["SHAMAN"]["bg3"]["fonte"] = "https://example.com"
        r = " ".join(f.defeitos(d))
        self.assertIn("KENSAI: sem a linha do Baldur's Gate 3", r)
        self.assertIn("SHAMAN: a linha do Baldur's Gate 3 sem link do bg3.wiki", r)
        self.assertIn("**BG3 / 5ª edição.**", f.linha_bg3(D["classes"]["KENSAI"]))
        self.assertIn("(nível ", f.linha_bg3(D["classes"]["PALADIN"]))

    def test_le_a_classe_pura_e_o_kit_da_tabela(self):
        self.assertEqual(f.do_jogo("| Classe ou kit | Vida |\n| MAGE | 4 |\n| MAGE: DIVINER | 4 |\n| MAGE | 8 |\n"), ["MAGE", "DIVINER"])


class Livro(unittest.TestCase):
    def test_indice_sem_repetir_a_pagina(self):
        x = '<p n="N" v="Diviner"/>\n <p n="L" v="SM\\DD03393.htm"/><p n="N" v="Diviner"/><p n="L" v="SM\\DD03393.htm"/><p n="N" v="Capa"/>'
        self.assertEqual(l.indice(x), [("SM", "03393", "Diviner")])

    def test_limpa_a_pagina(self):
        self.assertEqual(l.limpar("<html><head><title>x</title></head><b>Garra</b>\r\n 1d4<br>&amp; mordida"), "Garra 1d4\n& mordida")


if __name__ == "__main__":
    unittest.main()
