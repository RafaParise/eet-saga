#!/usr/bin/env python3
import unittest

import recrutaveis as r


def mod(nome="Gavin NPC", jogos=("BG2EE", "EET"), sinais=("Quality mod",), categoria="npc"):
    return {"nome": nome, "jogos": list(jogos), "sinais": list(sinais), "categoria": categoria, "urls": ["https://x/" + nome], "texto": ""}


class Julgar(unittest.TestCase):
    def test_decisoes(self):
        self.assertEqual(r.julgar(mod())[0], "sim")
        self.assertEqual(r.julgar(mod(jogos=["IWDEE"]))[0], "converter")
        for m in (mod(jogos=["BG2"]), mod(sinais=["Mod that could cause problems"]), mod(sinais=["Mod not translated"]),
                  mod(sinais=["Mod to avoid or obsolete"]), mod(categoria="npc_other"), mod(nome="Khalid BG2")):
            self.assertEqual(r.julgar(m)[0], "nao", m)

    def test_contagem_sem_repetir_e_fora_da_categoria(self):
        texto, n = r.montar([mod(), mod(), mod(nome="Ina", jogos=["IWDEE"]), mod(categoria="item")])
        self.assertEqual(n, {"sim": 1, "converter": 1, "nao": 0})
        self.assertIn("2 entradas", texto)

    def test_escolhidos_so_personagem(self):
        self.assertEqual([m["nome"] for m in r.escolhidos([mod(), mod(), mod(nome="Pocao", categoria="item"), mod(nome="Khalid BG2")])], ["Gavin NPC"])

    def test_escolher(self):
        texto, sem = r.escolher([mod(), mod(nome="Ina", jogos=["IWDEE"]), mod(nome="Khalid BG2")], {"Gavin NPC": "clérigo"})
        self.assertIn("  1. Gavin NPC: clérigo", texto)
        self.assertEqual(sem, ["Ina"])
        self.assertNotIn("Khalid", texto)


if __name__ == "__main__":
    unittest.main()
