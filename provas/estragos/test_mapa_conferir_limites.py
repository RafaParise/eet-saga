"""Teste para estragos - prova que conferir retorna 2 quando mapa nao instalado."""
import tempfile
import unittest
from pathlib import Path

import mapa


class TestConferirNaoInstalado(unittest.TestCase):
    """Prova que conferir retorna 2 quando o mapa nao esta instalado."""

    def test_conferir_nao_instalado(self):
        """conferir retorna 2 se o WeiDU.log nao indica instalacao do mod."""
        with tempfile.TemporaryDirectory() as d:
            jogo = Path(d)
            # Criar um WeiDU.log que NAO menciona o mod bp-bgt-worldmap
            log = jogo / "WeiDU.log"
            log.write_text("Algum outro mod instalado\nOUTRO MOD\n")
            # Nao criar o diretorio override nem backup
            # conferir deve detectar que o mapa nao esta instalado
            resultado = mapa.conferir(jogo)
            self.assertEqual(resultado, 2, "conferir deve retornar 2 quando mapa nao esta instalado")


if __name__ == "__main__":
    unittest.main()
