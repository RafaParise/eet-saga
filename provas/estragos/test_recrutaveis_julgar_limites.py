#!/usr/bin/env python3
import unittest

import recrutaveis as r


def mod(nome="Gavin NPC", jogos=("BG2EE", "EET"), sinais=("Quality mod",), categoria="npc", urls=None):
    if urls is None:
        urls = ["https://github.com/example/" + nome.replace(" ", "-").lower()]
    return {"nome": nome, "jogos": list(jogos), "sinais": list(sinais), "categoria": categoria, "urls": urls, "texto": ""}


class JulgarMutante(unittest.TestCase):
    def test_mao_apenas_no_nome(self):
        """Trecho 'Shar-Teel' apenas no nome, não nas URLs: original (or) dá NAO. Com and estragado daria SIM (bug)."""
        m = mod(nome="Shar-Teel", urls=["https://github.com/example/outro-mod"])
        self.assertEqual(r.julgar(m)[0], "nao")

    def test_mao_apenas_na_url(self):
        """Trecho 'Shar-Teel' apenas na URL, não no nome: original (or) dá NAO. Com and estragado daria SIM (bug)."""
        m = mod(nome="Outro Mod", urls=["https://github.com/example/Shar-Teel"])
        self.assertEqual(r.julgar(m)[0], "nao")

    def test_sem_match_mao(self):
        """Sem trecho do MAO em lugar nenhum: segue para outras regras."""
        m = mod(nome="Gavin NPC", urls=["https://github.com/example/gavin"])
        self.assertEqual(r.julgar(m)[0], "sim")


if __name__ == "__main__":
    unittest.main()
