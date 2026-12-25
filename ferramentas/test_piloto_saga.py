#!/usr/bin/env python3
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import piloto_saga as ps

OK = "== 1 20 GB livres. ub: componentes [0]\n   ok: ub instalado e o jogo abriu\n"
TESTE = "PAROU: scs: o teste do jogo saiu 2 (0 = abriu sem falta nova); veja x\n"
WEIDU = "PAROU: scs: weidu saiu 2, faltaram [6500]; veja x\n"


class Piloto(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.base = Path(t.name)
        (self.base / "eet").mkdir()
        (self.base / "eet/WeiDU.log").write_text("")
        (self.base / ".instalar-mods.json").write_text(json.dumps({"feitos": {"scs": {"teste": 2}}}))

    def test_decidir(self):
        self.assertEqual(ps.decidir(OK + TESTE), ("testar", "scs"))
        self.assertEqual(ps.decidir(OK + WEIDU)[0], "parar")
        self.assertEqual(ps.decidir(OK + TESTE + OK)[0], "parar")
        self.assertEqual(ps.decidir(OK + ps.FIM + ". Registro")[0], "fim")
        self.assertEqual(ps.decidir("NAO da para instalar:\n  - disco\n")[0], "parar")

    def test_trecho_pronto_continua_e_trecho_velho_nao_conta(self):
        trecho = "Pronto ate 'leui'. Registro em x\n"
        self.assertEqual(ps.decidir(OK + trecho), ("continuar", "leui"))
        self.assertEqual(ps.decidir(OK + trecho + WEIDU)[0], "parar")
        self.assertTrue(self.simular([OK + trecho, ps.FIM], [], [(0, "")] * 11)[0])

    def test_fim_e_o_ultimo_passo_e_lista_velha_continua(self):
        """O instalador aberto com a lista antiga acaba no univo-espera; os passos novos ainda tem de entrar (23/12/2026)."""
        self.assertEqual(ps.FIM, f"Pronto ate '{ps.NOMES[-1]}'")
        self.assertEqual(ps.decidir("Pronto ate 'univo-espera'. Registro em x\n"), ("continuar", "univo-espera"))

    def test_unidade_vem_do_nome_da_base(self):
        self.assertEqual((ps.unidade("/x/EET-iwd"), ps.unidade("/x/EET-saga/")), ("eet-iwd", "eet-saga"))

    def test_vozes_so_se_o_mod_entrou_e_reprovada_para(self):
        (self.base / "eet/WeiDU.log").write_text("~VOZES_IWD/VOZES_IWD.TP2~ #1 #0 // x\n")
        pronta, partes = self.simular([ps.FIM], [], [(0, ""), (1, "som falta")])
        self.assertFalse(pronta)
        self.assertIn("Vozes", partes[-1][0])

    def simular(self, saidas, testes, comandos=()):
        """saidas: o instalar.out a cada volta; testes: resultado do testar_de_novo; comandos: (saida, texto) de cada rodar."""
        saidas, testes, comandos, fim = list(saidas), list(testes), list(comandos), []
        out = self.base / "instalar.out"
        out.write_text(saidas.pop(0))

        def retomar(_b):
            out.write_text(saidas.pop(0))
            return True
        with patch.object(ps, "ativa", return_value=False), patch.object(ps, "retomar", side_effect=retomar), \
                patch.object(ps, "testar_de_novo", side_effect=lambda *_: testes.pop(0)), patch.object(ps.time, "sleep"), \
                patch.object(ps, "rodar", side_effect=lambda *_: comandos.pop(0)), \
                patch.object(ps, "terminar", side_effect=lambda _b, p, partes: fim.append((p, partes)) or 0), \
                contextlib.redirect_stdout(io.StringIO()):
            ps.seguir(self.base)
        return fim[0]

    def test_tela_falhou_retoma_e_termina(self):
        self.assertTrue(self.simular([TESTE, ps.FIM], [True], [(0, "")] * 11)[0])

    def test_mesmo_passo_duas_vezes_para(self):
        self.assertFalse(self.simular([TESTE, TESTE], [True])[0])

    def test_erro_do_weidu_para_sem_testar(self):
        self.assertFalse(self.simular([WEIDU], [])[0])

    def test_conferencia_reprovada_nao_poe_equipe(self):
        self.assertFalse(self.simular([ps.FIM], [], [(0, ""), (0, ""), (1, "FAIL")])[0])

    def test_testar_de_novo_acerta_o_registro(self):
        r = [(2, ""), (0, "")]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(ps.testar_de_novo(self.base, "scs", espera=0, executar=lambda *_: r.pop(0)))
        self.assertEqual(json.loads((self.base / ".instalar-mods.json").read_text())["feitos"]["scs"]["teste"], 0)


if __name__ == "__main__":
    unittest.main()
