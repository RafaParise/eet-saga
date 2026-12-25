import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testar_jogo as tj  # noqa: E402

SAIDA_BOA = """INFO: ERROR! Failed to load file (install:/dialogf.tlk) at path: /x/dialogf.tlk
INFO: Baldur's Gate - Enhanced Edition Trilogy v2.7.3.0
INFO: ERROR! Failed to load file (install:/music/mx1602.mus) at path: /x/music/mx1602.mus
"""

TP2_LOG = """// Log of Currently Installed WeiDU Mods
// The top of the file is the 'oldest' mod
~EET/EET.TP2~ #0 #0 // EET core (resource importation): v15.0
~BGEECLASSICMOVIES/BGEECLASSICMOVIES.TP2~ #0 #6 // Restore BG1 Chapter and Dream Screens: v2.4.1
"""


def jogo_falso(pasta, texto, dormir=False):
    exe = pasta / "BaldursGateII"
    corpo = "cat <<'FIM'\n" + texto + "FIM\n" + ("sleep 30\n" if dormir else "")
    exe.write_text("#!/bin/sh\n" + corpo)
    exe.chmod(0o755)


def jogo_falso_weidu(pasta, texto_weidu=None):
    exe = pasta / "BaldursGateII"
    exe.write_text("#!/bin/sh\nexit 0\n")
    exe.chmod(0o755)
    if texto_weidu:
        (pasta / "WeiDU.log").write_text(texto_weidu)


def rodar(*args):
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        codigo = tj.main(list(args))
    return codigo, saida.getvalue()


class TestarJogo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self.tmp.name)
        self.log = str(self.pasta / "log.txt")

    def tearDown(self):
        self.tmp.cleanup()

    def test_ler_saida(self):
        versao, faltas = tj.ler_saida(SAIDA_BOA)
        self.assertEqual(versao, "Baldur's Gate - Enhanced Edition Trilogy v2.7.3.0")
        self.assertEqual(faltas, ["dialogf.tlk", "music/mx1602.mus"])

    def test_so_linha_de_base_da_zero(self):
        jogo_falso(self.pasta, SAIDA_BOA)
        codigo, saida = rodar(str(self.pasta), "--segundos", "5", "--log", self.log)
        self.assertEqual(codigo, 0, saida)

    def test_falta_nova_da_um(self):
        jogo_falso(self.pasta, SAIDA_BOA + "INFO: ERROR! Failed to load file (install:/music/bf3.mus) at path: /x\n")
        codigo, saida = rodar(str(self.pasta), "--segundos", "5", "--log", self.log)
        self.assertEqual(codigo, 1)
        self.assertIn("FALTA music/bf3.mus", saida)

    def test_fecha_o_jogo_no_tempo(self):
        jogo_falso(self.pasta, SAIDA_BOA, dormir=True)
        codigo, _ = rodar(str(self.pasta), "--segundos", "1", "--log", self.log)
        self.assertEqual(codigo, 0)

    def test_sem_executavel(self):
        codigo, _ = rodar(str(self.pasta), "--log", self.log)
        self.assertEqual(codigo, 2)

    def test_headless_com_weidu_log(self):
        """Teste novo modo headless - verifica WeiDU.log em vez de display."""
        jogo_falso_weidu(self.pasta, TP2_LOG)
        codigo, saida = rodar(str(self.pasta), "--headless")
        # WeiDU.log existe e tem componentes -> versao encontrada
        self.assertEqual(codigo, 0, saida)
        self.assertIn("instalado via WeiDU", saida)

    def test_headless_sem_weidu_log(self):
        """Teste modo headless sem WeiDU.log - retorna 2."""
        jogo_falso_weidu(self.pasta, None)  # sem WeiDU.log
        codigo, saida = rodar(str(self.pasta), "--headless")
        self.assertEqual(codigo, 2, saida)
        self.assertIn("nao existe ou nao tem componentes", saida)

    def test_versao_nao_lida_mas_chegou_no_menu_retorna_zero(self):
        """Motor Linux nao imprime versao; se chegou ao menu (LUA), retorna 0."""
        sem_versao = "INFO: ERROR! Failed to load file (install:/dialogf.tlk) at path: /x/dialogf.tlk\nLUA: UI string not found: Recent events text will go here.\nLUA: Initializing Quests\n"
        jogo_falso(self.pasta, sem_versao)
        codigo, saida = rodar(str(self.pasta), "--segundos", "5", "--log", self.log)
        self.assertEqual(codigo, 0, saida)
        self.assertIn("versao nao lida", saida)

    def test_headless_com_versao_falsa_ptbr_e_enus(self):
        """WeiDU.log com componentes em qualquer idioma valida instalacao (pt_BR e en_US)."""
        tp2_ptbr = """// Log of Currently Installed WeiDU Mods
~EET/EET.TP2~ #0 #0 // EET core: v15.0
~BGEECLASSICMOVIES/BGEECLASSICMOVIES.TP2~ #0 #6 // Restore BG1 Chapter and Dream Screens: v2.4.1
"""
        tp2_enus = """// Log of Currently Installed WeiDU Mods
~EET/EET.TP2~ #0 #0 // EET core: v15.0
~SUBRACE/SUBRACE.TP2~ #0 #0 // Subrace: v0.3.1
"""
        for nome, tp2 in (("pt_BR", tp2_ptbr), ("en_US", tp2_enus)):
            jogo_falso_weidu(self.pasta, tp2)
            codigo, saida = rodar(str(self.pasta), "--headless")
            self.assertEqual(codigo, 0, f"{nome}: {saida}")
            self.assertIn("instalado via WeiDU", saida)


if __name__ == "__main__":
    unittest.main()