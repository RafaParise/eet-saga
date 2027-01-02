#!/usr/bin/env python3
"""test_novo.py - prova que filtra arquivos .log e override/ui.menu corretamente"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesma_data as m  # noqa: E402


class Teste(unittest.TestCase):
    def test_filtra_log_e_ui_menu(self):
        """Prova que .log e override/ui.menu são filtrados (não aparecem em arquivos)"""
        with tempfile.TemporaryDirectory() as t:
            origem, copia = Path(t) / "origem", Path(t) / "_prova-teste"
            for d in (origem, copia):
                d.mkdir()
                # Arquivo .log que NÃO deve aparecer nos resultados
                (d / "arquivo.log").write_bytes(b"conteudo log")
                (d / "arquivo.log").touch()
                # override/ui.menu que NÃO deve aparecer nos resultados
                override_dir = d / "override"
                override_dir.mkdir()
                (override_dir / "ui.menu").write_bytes(b"menu")
                (override_dir / "ui.menu").touch()
                # Arquivo normal que deve aparecer
                (d / "normal.txt").write_bytes(b"conteudo")
            
            # Com a ferramenta certa, arquivos() não deve incluir .log nem ui.menu
            origem_files = m.arquivos(origem)
            self.assertNotIn("arquivo.log", origem_files, "arquivo.log deve ser filtrado")
            self.assertNotIn("override/ui.menu", origem_files, "override/ui.menu deve ser filtrado")
            self.assertIn("normal.txt", origem_files, "normal.txt deve estar presente")


if __name__ == "__main__":
    unittest.main()
