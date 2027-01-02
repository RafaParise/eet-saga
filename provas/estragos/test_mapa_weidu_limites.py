"""test_novo.py - testes para pegar estragos na funcao weidu"""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

import mapa


class TestWeidu(unittest.TestCase):
    def test_weidu_escreve_log_com_stdout_mais_stderr(self):
        """weidu escreve o log concatenando stdout e stderr, nao subtraindo"""
        with tempfile.TemporaryDirectory() as tmp:
            jogo = Path(tmp) / "jogo"
            jogo.mkdir()
            (jogo / "bp-bgt-worldmap").mkdir()
            (jogo / "bp-bgt-worldmap" / "setup-bp-bgt-worldmap.tp2").write_text("")

            mock_result = MagicMock()
            mock_result.returncode = 0
            mock_result.stdout = "stdout texto"
            mock_result.stderr = "stderr texto"

            with patch("mapa.subprocess.run", return_value=mock_result) as mock_run:
                rc = mapa.weidu(jogo, "--force-install", "0")

                self.assertEqual(rc, 0)
                mock_run.assert_called_once()

                log_file = jogo.parent / f"weidu-mapa-{jogo.name}.log"
                self.assertTrue(log_file.exists())
                conteudo = log_file.read_text(encoding="utf-8")
                self.assertEqual(conteudo, "stdout textostderr texto")

    def test_weidu_retorna_codigo_do_processo(self):
        """weidu retorna o returncode do subprocesso"""
        with tempfile.TemporaryDirectory() as tmp:
            jogo = Path(tmp) / "jogo"
            jogo.mkdir()
            (jogo / "bp-bgt-worldmap").mkdir()
            (jogo / "bp-bgt-worldmap" / "setup-bp-bgt-worldmap.tp2").write_text("")

            mock_result = MagicMock()
            mock_result.returncode = 42
            mock_result.stdout = "out"
            mock_result.stderr = "err"

            with patch("mapa.subprocess.run", return_value=mock_result):
                rc = mapa.weidu(jogo)
                self.assertEqual(rc, 42)


if __name__ == "__main__":
    unittest.main()
