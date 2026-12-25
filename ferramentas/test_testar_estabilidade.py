#!/usr/bin/env python3
import contextlib
import io
import os
import signal
import subprocess
from unittest.mock import patch, MagicMock
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import testar_estabilidade as tse


class TestarEstabilidade(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_encontrar_executavel_baldurs_gate(self):
        """Encontra BaldursGateII."""
        exe = self.pasta / "BaldursGateII"
        exe.write_text("#!/bin/sh\necho 'test'\n")
        exe.chmod(0o755)
        result = tse.encontrar_executavel(self.pasta)
        self.assertEqual(result, exe)

    def test_encontrar_executavel_baldur_gate(self):
        """Encontra BaldursGate (BG1)."""
        exe = self.pasta / "BaldursGate"
        exe.write_text("#!/bin/sh\necho 'test'\n")
        exe.chmod(0o755)
        result = tse.encontrar_executavel(self.pasta)
        self.assertEqual(result, exe)

    def test_encontrar_executavel_icewind(self):
        """Encontra IcewindDale."""
        exe = self.pasta / "IcewindDale"
        exe.write_text("#!/bin/sh\necho 'test'\n")
        exe.chmod(0o755)
        result = tse.encontrar_executavel(self.pasta)
        self.assertEqual(result, exe)

    def test_encontrar_executavel_nenhum(self):
        """Retorna None se nenhum executavel encontrado."""
        result = tse.encontrar_executavel(self.pasta)
        self.assertIsNone(result)

    def test_verificar_segfault_detectado(self):
        """Detecta segfault no log."""
        log = "Segmentation fault (core dumped)"
        detectado, sinal = tse.verificar_segfault(log)
        self.assertTrue(detectado)
        self.assertEqual(sinal, "Segmentation fault")

    def test_verificar_segfault_double_free(self):
        """Detecta double free no log."""
        log = "free(): invalid pointer"
        detectado, sinal = tse.verificar_segfault(log)
        self.assertTrue(detectado)

    def test_verificar_segfault_sem_segfault(self):
        """Retorna False se nenhum segfault."""
        log = "Successfully installed"
        detectado, sinal = tse.verificar_segfault(log)
        self.assertFalse(detectado)
        self.assertIsNone(sinal)

    def test_verificar_erros_criticos_fatais(self):
        """Detecta erros críticos."""
        log = "ERROR! Fatal error occurred"
        problemas = tse.verificar_erros_criticos(log)
        self.assertEqual(len(problemas), 1)

    def test_verificar_erros_criticos_normal(self):
        """Log normal sem erros críticos."""
        log = "Loading game data..."
        problemas = tse.verificar_erros_criticos(log)
        self.assertEqual(len(problemas), 0)

    def test_analisar_log_carregamento_ok(self):
        """Analisa log com carregamento ok."""
        log = "LUA: Initializing Quests"
        analise = tse.analisar_log(log, "")
        self.assertTrue(analise["carregamento_ok"])

    def test_analisar_log_sem_carregamento(self):
        """Analisa log sem carregamento."""
        log = "Loading..."
        analise = tse.analisar_log(log, "")
        self.assertFalse(analise["carregamento_ok"])

    def test_eet_instalado_detectado(self):
        """Verifica se EET_END é detectado no WeiDU.log (maiúsculas não importam)."""
        # O WeiDU grava como foi chamado: EET_end/EET_end.tp2 ou similar
        log = "setup-eet_end/eet_end.tp2~ #0 #0 SUCCESSFULLY INSTALLED"
        self.assertTrue(tse.verificar_eet_instalado(log))

        log_maiusculo = "EET_END/EET_END.TP2~ #0 #0"
        self.assertTrue(tse.verificar_eet_instalado(log_maiusculo))

    def test_eet_instalado_mais_variedade(self):
        """Testa diferentes formatos de caminho no WeiDU.log."""
        casos = [
            "~EET_end/EET_end.tp2~ #0 #0",
            "EET_end/EET_end.tp2~",
            "eet_end/eet_end.tp2~",  # minúsculas
        ]
        for log in casos:
            self.assertTrue(tse.verificar_eet_instalado(log), f"Falhou para: {log}")

    def test_eet_instalado_nao_detectado(self):
        """Verifica que EET não instalação é detectado."""
        log = "Some other mod installed"
        self.assertFalse(tse.verificar_eet_instalado(log))

    def _main_com_saida(self, codigo):
        """main() com um jogo falso que chega ao menu e sai sozinho com o código dado."""
        (self.pasta / "BaldursGateII").write_text("falso")
        (self.pasta / "WeiDU.log").write_text("~EET_end/EET_end.tp2~ #0 #0\n")

        class FakeProc:
            pid = 12345
            returncode = codigo

            def __init__(self, *args, **kwargs):
                kwargs["stdout"].write("LUA: Initializing Quests\n")
                kwargs["stdout"].flush()

            def wait(self, timeout=None):
                return codigo

        with patch("testar_estabilidade.subprocess.Popen", FakeProc):
            with patch.dict(os.environ, {"DISPLAY": ":0"}, clear=True):
                return tse.main([str(self.pasta), "--minutos", "5", "--log", str(self.pasta / "log.txt")])

    def test_jogo_saida_antes_tempo_é_fail(self):
        """Sair antes do tempo reprova com QUALQUER código, mesmo depois do menu."""
        for codigo in (0, 1, 2, -11, -6):
            with self.subTest(codigo=codigo):
                self.assertEqual(self._main_com_saida(codigo), 1)

    def test_morto_pelo_sistema_antes_do_tempo_reprova(self):
        """-9 que não veio do nosso kill() (ex.: falta de memória) não é tempo cumprido."""
        self.assertEqual(self._main_com_saida(-9), 1)

    def test_pasta_sem_executavel_devolve_2(self):
        with patch.dict(os.environ, {"DISPLAY": ":0"}, clear=True):
            self.assertEqual(tse.main([str(self.pasta), "--log", str(self.pasta / "log.txt")]), 2)

    def test_execucao_teste_sem_tela(self):
        """Sem DISPLAY e sem WAYLAND_DISPLAY deve retornar erro 2."""
        # Testar main() com ambiente sem tela usando patch
        exe = self.pasta / "BaldursGateII"
        exe.write_text("#!/bin/sh\necho 'ok'\nexit 0\n")
        exe.chmod(0o755)

        log_tmp = self.pasta / "log.txt"

        # Simular ambiente sem tela
        env_sem_tela = os.environ.copy()
        if "DISPLAY" in env_sem_tela:
            del env_sem_tela["DISPLAY"]
        if "WAYLAND_DISPLAY" in env_sem_tela:
            del env_sem_tela["WAYLAND_DISPLAY"]

        # Testar executar_teste sem tela - deve retornar 2
        with patch.dict(os.environ, env_sem_tela, clear=True):
            resultado = tse.main([str(self.pasta), "--minutos", "0", "--log", str(log_tmp)])
            self.assertEqual(resultado, 2)

    def test_main_weidu_log_com_eet_end_passa(self):
        """main() lê PASTA/WeiDU.log e com ~EET_end/EET_end.tp2~ deve passar (saída 0)."""
        from unittest.mock import patch

        # Criar executável falso
        exe = self.pasta / "BaldursGateII"
        exe.write_text("#!/bin/sh\necho 'LUA: Initializing Quests'\nsleep 60\nexit 0\n")
        exe.chmod(0o755)

        # Criar WeiDU.log com EET_END
        weidu = self.pasta / "WeiDU.log"
        weidu.write_text("~EET_end/EET_end.tp2~ #0 #0 SUCCESSFULLY INSTALLED\n")

        log_tmp = self.pasta / "log.txt"

        mortes = []

        class FakeProc:
            def __init__(self, *args, **kwargs):
                self.pid = 12345
                # Escrever conteúdo no arquivo de log
                log_file = kwargs.get("stdout")
                if log_file is not None:
                    log_file.write("LUA: Initializing Quests\n")
                    log_file.flush()

            def wait(self, timeout=None):
                raise subprocess.TimeoutExpired(cmd="jogo", timeout=timeout if timeout else 60.0)

            def kill(self):
                mortes.append(1)

        # Mock do Popen para não abrir jogo de verdade
        with patch("testar_estabilidade.subprocess.Popen", FakeProc):
            # DISPLAY presente para não cair na verificação de tela
            with patch.dict(os.environ, {"DISPLAY": ":0"}, clear=True):
                resultado = tse.main([str(self.pasta), "--minutos", "5", "--log", str(log_tmp)])
                self.assertEqual(resultado, 0)
                self.assertEqual(mortes, [1])

    def test_main_weidu_log_sem_eet_end_reprova(self):
        """main() sem ~EET_end/EET_end.tp2~ no WeiDU.log reprova (saída 1)."""
        from unittest.mock import patch

        # Criar executável falso
        exe = self.pasta / "BaldursGateII"
        exe.write_text("#!/bin/sh\necho 'LUA: Initializing Quests'\nsleep 60\nexit 0\n")
        exe.chmod(0o755)

        # WeiDU.log SEM EET_END
        weidu = self.pasta / "WeiDU.log"
        weidu.write_text("~Setup-Fixpack/Fixpack.tp2~ #0 #0\n")

        log_tmp = self.pasta / "log.txt"

        class FakeProc:
            def __init__(self, *args, **kwargs):
                self.pid = 12345
                # Escrever conteúdo no arquivo de log
                log_file = kwargs.get("stdout")
                if log_file is not None:
                    log_file.write("LUA: Initializing Quests\n")
                    log_file.flush()

            def wait(self, timeout=None):
                raise subprocess.TimeoutExpired(cmd="jogo", timeout=timeout if timeout else 60.0)

            def kill(self):
                pass

        with patch("testar_estabilidade.subprocess.Popen", FakeProc):
            with patch.dict(os.environ, {"DISPLAY": ":0"}, clear=True):
                resultado = tse.main([str(self.pasta), "--minutos", "5", "--log", str(log_tmp)])
                self.assertEqual(resultado, 1)

    def test_main_saida_zero_antes_tempo_reprova(self):
        """Jogo que sai com código 0 ANTES do tempo pedido reprova (saída 1)."""
        from unittest.mock import patch

        exe = self.pasta / "BaldursGateII"
        exe.write_text("#!/bin/sh\necho 'LUA: Initializing Quests'\nexit 0\n")
        exe.chmod(0o755)

        weidu = self.pasta / "WeiDU.log"
        weidu.write_text("~EET_end/EET_end.tp2~ #0 #0\n")

        log_tmp = self.pasta / "log.txt"

        class FakeProc:
            def __init__(self, *args, **kwargs):
                self.pid = 12345

            def wait(self, timeout=None):
                # Termina imediatamente com código 0 (antes do tempo)
                return None

            def kill(self):
                pass

            @property
            def returncode(self):
                return 0

        with patch("testar_estabilidade.subprocess.Popen", FakeProc):
            with patch.dict(os.environ, {"DISPLAY": ":0"}, clear=True):
                resultado = tse.main([str(self.pasta), "--minutos", "5", "--log", str(log_tmp)])
                self.assertEqual(resultado, 1)

    def test_main_saida_2_antes_tempo_reprova_com_1(self):
        """Jogo que sai sozinho com código 2 antes do tempo é FAIL (1), não erro de execução (2)."""
        from unittest.mock import patch

        exe = self.pasta / "BaldursGateII"
        exe.write_text("#!/bin/sh\nexit 2\n")
        exe.chmod(0o755)

        weidu = self.pasta / "WeiDU.log"
        weidu.write_text("~EET_end/EET_end.tp2~ #0 #0\n")

        log_tmp = self.pasta / "log.txt"

        class FakeProc:
            def __init__(self, *args, **kwargs):
                self.pid = 12345

            def wait(self, timeout=None):
                return None

            def kill(self):
                pass

            @property
            def returncode(self):
                return 2

        with patch("testar_estabilidade.subprocess.Popen", FakeProc):
            with patch.dict(os.environ, {"DISPLAY": ":0"}, clear=True):
                resultado = tse.main([str(self.pasta), "--minutos", "5", "--log", str(log_tmp)])
                self.assertEqual(resultado, 1)

    def test_main_oserror_ao_abrir_devolve_2(self):
        """Exceção ao abrir o jogo (OSError no Popen) devolve 2."""
        from unittest.mock import patch

        exe = self.pasta / "BaldursGateII"
        exe.write_text("#!/bin/sh\nexit 0\n")
        exe.chmod(0o755)

        log_tmp = self.pasta / "log.txt"

        class FakeProc:
            def __init__(self, *args, **kwargs):
                raise OSError("No such file or directory")

        with patch("testar_estabilidade.subprocess.Popen", FakeProc):
            with patch.dict(os.environ, {"DISPLAY": ":0"}, clear=True):
                resultado = tse.main([str(self.pasta), "--minutos", "5", "--log", str(log_tmp)])
                self.assertEqual(resultado, 2)


if __name__ == "__main__":
    unittest.main()
