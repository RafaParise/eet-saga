"""Teste que reprova estragos na função frentes()."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import terminais as t


class TestFrentesSplitTituloComPipe(unittest.TestCase):
    """Prova que o split da linha 49 deve usar maxsplit=3, não 4, quando o título contém pipe."""

    def test_frentes_titulo_com_pipe_preserva_tudo(self):
        """Com maxsplit=3 o título com pipe fica inteiro; com 4 o unpacking estoura (ValueError)."""
        linha = "sessao1|bash| /p/test|title with | pipe"

        def roda_falsa(cmd, maquina=None, espera=12):
            if cmd and "list-panes" in cmd:
                return linha
            return None

        with tempfile.TemporaryDirectory() as d:
            sock_path = Path(d) / "test.sock"
            sock_path.touch()
            with mock.patch.multiple(t, CASA=Path(d), FORA={}, roda=roda_falsa):
                resultado = t.frentes()

            self.assertEqual(len(resultado), 1)
            self.assertEqual(resultado[0]["titulo"], "title with | pipe")


if __name__ == "__main__":
    unittest.main()
