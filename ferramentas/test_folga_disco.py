#!/usr/bin/env python3
"""Teste do folga_disco.sh: as medidas de 28/12/2026 e os dois jeitos de faltar disco."""
import os, subprocess, tempfile, unittest
from pathlib import Path
AQUI = Path(__file__).resolve().parent
G = 10**9


def roda(dado, metadado, solto, **env):
    """dado e metadado = (tamanho, usado) em GB; solto = nao alocado em GB."""
    texto = (f"Overall:\n    Device unallocated:\t\t{int(solto * G)}\n\n"
             f"Data,single: Size:{int(dado[0] * G)}, Used:{int(dado[1] * G)} (97.04%)\n"
             f"   /dev/x\t{int(dado[0] * G)}\n\n"
             f"Metadata,DUP: Size:{int(metadado[0] * G)}, Used:{int(metadado[1] * G)} (74.22%)\n")
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
        f.write(texto); f.flush()
        r = subprocess.run(["bash", AQUI / "folga_disco.sh"], capture_output=True, text=True, env={**os.environ, "USO": f.name, **env})
    return r.returncode, r.stdout


class Folga(unittest.TestCase):
    def test_medida_de_28_12_passa(self):
        s, t = roda((423.06, 410.55), (41.51, 30.81), 4.29)
        self.assertEqual(s, 0, t); self.assertIn("dado: 16 GB", t); self.assertIn("metadado: 10 GB", t)

    def test_falta_dado(self):
        self.assertEqual(roda((400, 395), (41, 30), 4)[0], 1)

    def test_falta_metadado_e_o_solto_nao_conta_duas_vezes(self):
        self.assertEqual(roda((423, 400), (35, 31), 20)[0], 1)

    def test_limites_mudam_por_variavel(self):
        self.assertEqual(roda((423, 410), (41, 30), 4, DADO="30")[0], 1)


if __name__ == "__main__":
    unittest.main()
