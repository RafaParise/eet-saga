import unittest

from inventario_weidu import decodificar, ler_log, tabela_md

EXEMPLO = """// Log of Currently Installed WeiDU Mods
// The top of the file is the 'oldest' mod
~EEFIXPACK/SETUP-EEFIXPACK.TP2~ #0 #0 // Core Fixes: Alpha 1
~CDTWEAKS/SETUP-CDTWEAKS.TP2~ #0 #60 // Weapon Animation Tweaks: v16
~cdtweaks\\setup-cdtweaks.tp2~ #0 #70 // Icewind Dale Casting Graphics [Andyr]: v16
~RUPERT/RUPERT.TP2~ #0 #0
~C#ENDLESSBG1/C#ENDLESSBG1.TP2~ #7 #0 // Endless BG1: Componente principal: 20
lixo que nao e linha de mod
"""


class TesteInventario(unittest.TestCase):
    def test_agrupa_por_mod_na_ordem(self):
        mods = ler_log(EXEMPLO)
        self.assertEqual(list(mods), ["EEFIXPACK", "CDTWEAKS", "RUPERT", "C#ENDLESSBG1"])

    def test_versao_e_contagem(self):
        mods = ler_log(EXEMPLO)
        self.assertEqual(mods["CDTWEAKS"]["versao"], "v16")
        self.assertEqual(len(mods["CDTWEAKS"]["componentes"]), 2)
        self.assertEqual(mods["EEFIXPACK"]["versao"], "Alpha 1")

    def test_sem_nome_nem_versao(self):
        mods = ler_log(EXEMPLO)
        self.assertEqual(mods["RUPERT"]["versao"], "")
        self.assertEqual(mods["RUPERT"]["componentes"], [(0, "")])

    def test_idioma_diferente_de_zero(self):
        # o log real do Rafael tem 18 componentes em #1, #4 e #7 (pt-BR = #7 no Endless BG1)
        mods = ler_log(EXEMPLO)
        self.assertEqual(mods["C#ENDLESSBG1"]["idioma"], "7")
        self.assertEqual(mods["C#ENDLESSBG1"]["versao"], "20")

    def test_bytes_invalidos_em_cp1252_nao_quebram(self):
        self.assertIsInstance(decodificar(b"\x81\xff ok"), str)

    def test_log_vazio(self):
        self.assertEqual(len(ler_log("")), 0)

    def test_decodifica_cp1252(self):
        self.assertEqual(decodificar("obrigatório".encode("cp1252")), "obrigatório")
        self.assertEqual(decodificar("obrigatório".encode("utf-8")), "obrigatório")

    def test_tabela(self):
        t = tabela_md(ler_log(EXEMPLO))
        self.assertIn("| 2 | CDTWEAKS | v16 | 2 |", t)
        self.assertIn("| 3 | RUPERT | ? | 1 |", t)


if __name__ == "__main__":
    unittest.main()
