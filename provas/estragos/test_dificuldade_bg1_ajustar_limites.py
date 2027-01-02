#!/usr/bin/env python3
"""Testes que pegam a mutação na linha 35 (or -> and)."""
import unittest

import dificuldade_bg1 as df

L1 = "SetPrivateProfileString('Game Options','Difficulty Level','5')"
L2 = "SetPrivateProfileString('Game Options','Maximum HP','1')"
L3 = "SetPrivateProfileString('Game Options','Suppress Extra Difficulty Damage','0')"
L4 = "SetPrivateProfileString('Game Options','No Difficulty Based XP Bonus','1')"
L5 = "SetPrivateProfileString('Game Options','Nightmare Bonus XP','1')"
L6 = "SetPrivateProfileString('Game Options','Nightmare Bonus Gold','0')"

ESP_VAZIO = L1 + "\n" + L2 + "\n" + L3 + "\n" + L4 + "\n" + L5 + "\n" + L6 + "\n"
ESP_TERMINA_NL = L1 + "\n" + L2 + "\n" + L3 + "\n" + L4 + "\n" + L5 + "\n" + L6 + "\n"
ESP_SEM_NL = L1 + "\n" + L2 + "\n" + L3 + "\n" + L4 + "\n" + L5 + "\n" + L6 + "\n"


class AjustarMutacaoLinha35(unittest.TestCase):
    """A mutação troca 'or' por 'and' na condição de adicionar newline antes de anexar."""

    def test_texto_vazio_nao_insere_newline_antes_da_primeira_linha(self):
        """Entrada vazia: a linha certa não coloca '\n' antes da primeira linha adicionada."""
        novo, _ = df.ajustar("")
        self.assertEqual(novo, ESP_VAZIO)

    def test_texto_que_ja_termina_em_newline_nao_duplica(self):
        """Entrada termina em '\n' e já tem a primeira chave certa: não duplica o '\n'."""
        novo, _ = df.ajustar(L1 + "\n")
        self.assertEqual(novo, ESP_TERMINA_NL)

    def test_texto_sem_newline_no_final_adiciona_um_apenas(self):
        """Entrada sem '\n' no final: adiciona um '\n' antes da primeira linha nova, não mais."""
        novo, _ = df.ajustar(L1)
        self.assertEqual(novo, ESP_SEM_NL)


if __name__ == "__main__":
    unittest.main()
