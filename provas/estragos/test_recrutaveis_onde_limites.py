#!/usr/bin/env python3
import unittest

import recrutaveis as r


def mod(nome="Gavin NPC", jogos=("BG2EE", "EET"), sinais=("Quality mod",), categoria="npc"):
    return {"nome": nome, "jogos": list(jogos), "sinais": list(sinais), "categoria": categoria, "urls": ["https://x/" + nome], "texto": ""}


class TestOndeEstragos(unittest.TestCase):
    """Testes para detectar estragos na função onde()"""

    def test_estrago_1_in_not_in_um(self):
        """Prova que o 'not in' no teste de BGEE/SoD estraga a função onde.
        
        Entrada: mod com BGEE e EET (sem BG2EE).
        Resultado certo: 'BG1' (um=True, dois=False → BG1)
        Resultado estragado: 'BG2' (um=False, dois=False → BG2)
        """
        m = mod(nome="Teste", jogos=("BGEE", "EET"))
        self.assertEqual(r.onde(m), "BG1")

    def test_estrago_2_in_not_in_dois(self):
        """Prova que o 'not in' no teste de BG2EE estraga a função onde.
        
        Entrada: mod com BG2EE e EET (sem BGEE/SoD).
        Resultado certo: 'BG2' (um=False, dois=True → BG2)
        Resultado estragado: 'BG1' (um=False, dois=False → BG1)
        """
        m = mod(nome="Teste", jogos=("BG2EE", "EET"))
        self.assertEqual(r.onde(m), "BG2")

if __name__ == "__main__":
    unittest.main()
