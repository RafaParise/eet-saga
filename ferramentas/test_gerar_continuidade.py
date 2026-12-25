import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_continuidade as g

ORIGINAL = "".join(f'IF\nPartyGoldGT({v})\nTHEN\nRESPONSE #100\nTakePartyGold({v})\n' +
                   (f'IncrementGlobal("FROM_IWD_PARTY_GOLD","GLOBAL",{v // 10})\n' if v >= 10 else "") + "END\n"
                   for v in (500000, 100000, 50000, 10000, 5000, 1000, 500, 100, 10, 5)) + \
    "IF\nPartyGoldGT(0)\nTHEN\nRESPONSE #100\nTakePartyGold(1)\nEND\n"


class T(unittest.TestCase):
    def test_volta_inteiro(self):
        for v in (0, 1, 5, 6, 10, 99, 100, 12345, 500000, 1234567):
            self.assertEqual(g.devolvido(g.roteiro_ouro(), v), v)

    def test_o_simulador_acusa_o_original(self):
        self.assertLessEqual(g.devolvido(ORIGINAL, 12345), 1235)

    def test_lista_vazia_tem_cabecalho_e_nenhum_item(self):
        self.assertEqual(g.VAZIA.splitlines(), ["2DA V1.0", "*", "      ITEMS"])

    def test_escombros_uma_vez_so_e_depois_da_cena(self):
        r = g.roteiro_escombros()
        self.assertIn('Global("CutScene01","AR0700",5)', r)
        self.assertIn('Global("UVDEVOLVE","GLOBAL",0)', r)
        self.assertLess(r.index('SetGlobal("UVDEVOLVE","GLOBAL",1)'), r.index("MoveContainerContents"))
        self.assertLess(r.index("GiveObjectGoldGlobal"), r.index('SetGlobal("K#ImportGold","GLOBAL",0)'))
        self.assertIn(f"AR0700*{g.BAU['nome']}", r)
        self.assertIn(f"fj_name = ~{g.BAU['nome']}~", g.arquivos()["univo_continuidade.tp2"])

    def test_equipamento_so_troca_a_destruicao(self):
        t = g.tp2_equipamento()
        self.assertEqual(t.count("REPLACE_TEXTUALLY"), len(g.DESTROI))
        self.assertIn('DestroyItem("MISC89_")', t)  # o amuleto do Edwin e recriado logo depois: sem isto ficariam dois
        self.assertEqual(t.count("PATCH_FAIL"), len(g.DESTROI))

    def test_companheiros(self):
        r = g.roteiro_companheiros()
        self.assertEqual(r.count("MoveGlobal("), len(g.COMPANHEIROS))
        self.assertEqual(len({p for *_, p in g.COMPANHEIROS}), len(g.COMPANHEIROS))  # ninguem em cima de ninguem
        for nome, dlg, _ in g.COMPANHEIROS:
            bloco = next(b for b in r.split("\nEND\n") if f'MoveGlobal("AR0406","{nome}"' in b)
            for pede in (f'BeenInParty("{nome}")', f'!InPartyAllowDead("{nome}")', f'!StateCheck("{nome}",STATE_REALLY_DEAD)', f'SetDialog("{dlg}")',
                         'ChangeAIScript("",OVERRIDE)', 'SetGlobal("KickedOut","LOCALS",1)'):
                self.assertIn(pede, bloco)
            # o roteiro do BG1 se destroi depois do capitulo 13: tem de sair antes de a pessoa entrar na area
            self.assertLess(bloco.index("OVERRIDE"), bloco.index("MoveGlobal("))
        self.assertFalse({"Khalid", "Dynaheir", "Skie"} & {n for n, *_ in g.COMPANHEIROS})

    def test_rebatiza_so_quem_o_bg2_repete(self):
        for velho, novo, *_ in g.REBATIZA:
            self.assertEqual(len(velho), len(novo))  # a conversa compilada nao pode mudar de tamanho
            self.assertIn(velho, {n.lower() for n, *_ in g.COMPANHEIROS})
        self.assertNotIn("Global\\", g.PESSOA)  # "Garrick" tambem e nome de temporizador

    def test_itens_unicos_ficam_com_o_dono(self):
        t = g.arquivos()["univo_continuidade.tp2"]
        self.assertIn("DESIGNATED 5", t)
        self.assertIn('~False() PartyHasItem(\\1)~', t)  # o bloco fica, so nunca vale
        self.assertIn("~bdsodimp~", t)

    def test_estalagens_do_bg1_fechadas_no_bg2(self):
        for i in ("fai", "jugg", "nashi", "esong"):
            self.assertIn(f'SetGlobal("cd_no_travel_{i}_all","GLOBAL",1)', g.roteiro_companheiros())

    def test_nao_encosta_no_univo_eet(self):
        self.assertEqual(g.PASTA.name, "univo_continuidade")


if __name__ == "__main__":
    unittest.main()
