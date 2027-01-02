import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import componentes_velhos as c


class TestAntes(unittest.TestCase):
    def setUp(self):
        c.antes.cache_clear()
        c.na_hora.cache_clear()
        c.raiz.cache_clear()

    @patch('componentes_velhos.subprocess.run')
    def test_antes_com_sucesso_retorna_conteudo(self, mock_run):
        """returncode=0: certo devolve stdout, ambas estragadas devolvem None"""
        def side_effect(*args, **kwargs):
            cmd = args[0]
            if cmd[:2] == ['git', 'rev-parse']:
                return MagicMock(stdout="/fake/root\n", returncode=0)
            elif cmd[:2] == ['git', 'rev-list']:
                return MagicMock(stdout="abc123\n", returncode=0)
            elif cmd[:2] == ['git', 'show']:
                return MagicMock(stdout=b"conteudo do arquivo", returncode=0)
            return MagicMock(stdout="", returncode=1)

        mock_run.side_effect = side_effect

        resultado = c.antes(Path("/fake/repo"), 1234567890, Path("/fake/root/mods/univo_eet/univo_eet.tp2"))

        self.assertEqual(resultado, b"conteudo do arquivo")

    @patch('componentes_velhos.subprocess.run')
    def test_antes_com_erro_um_retorna_none(self, mock_run):
        """returncode=1: certo devolve None, estragada '==1' devolve stdout"""
        def side_effect(*args, **kwargs):
            cmd = args[0]
            if cmd[:2] == ['git', 'rev-parse']:
                return MagicMock(stdout="/fake/root\n", returncode=0)
            elif cmd[:2] == ['git', 'rev-list']:
                return MagicMock(stdout="abc123\n", returncode=0)
            elif cmd[:2] == ['git', 'show']:
                return MagicMock(stdout=b"nao deveria vir", returncode=1)
            return MagicMock(stdout="", returncode=1)

        mock_run.side_effect = side_effect

        resultado = c.antes(Path("/fake/repo"), 1234567890, Path("/fake/root/mods/univo_eet/univo_eet.tp2"))

        self.assertIsNone(resultado)


if __name__ == "__main__":
    unittest.main()
