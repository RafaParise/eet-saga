#!/usr/bin/env python3
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

import componentes as c


class ListarEstragos(unittest.TestCase):
    def test_listar_retorna_componentes_do_json_instalador(self):
        # A linha certa constrói "...stem + '.log'"; a estragada faz
        # "stem - '.log'" e lança TypeError antes de consultar o instalador.
        copia = Path(tempfile.mkdtemp())
        tp2 = copia / "MOD" / "mod.tp2"
        lingua = 0
        tmp = Path(tempfile.mkdtemp())
        esperado = [{"number": 10, "name": "A"}]
        with patch("componentes.subprocess.run") as executou:
            executou.return_value.stdout = b'[{"number": 10, "name": "A"}]\n'
            resultado = c.listar(copia, tp2, lingua, tmp)
        self.assertEqual(resultado, esperado)


if __name__ == "__main__":
    unittest.main()
