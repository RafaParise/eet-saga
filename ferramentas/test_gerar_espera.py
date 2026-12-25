import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import gerar_espera as g


class Espera(unittest.TestCase):
    def test_arquivo_em_dia(self):
        self.assertEqual(g.SAIDA.read_text(), g.gerar())

    def test_posicoes_unicas(self):
        p = [(a, x, y) for _, a, x, y, _ in g.lugares()]
        self.assertEqual(len(p), len(set(p)))
        self.assertTrue(all(x and y for _, x, y in p))

    def test_troca_poupa_terceiros(self):
        antigo = 'ActionOverride("Terl",EscapeArea())\nLeaveParty()\nEscapeArea()'
        novo = re.sub(r"([^,])EscapeArea\(\)", lambda m: m.group(1) + g.acao("AR0406", 1, 2), antigo)
        self.assertIn('ActionOverride("Terl",EscapeArea())', novo)
        self.assertTrue(novo.endswith('EscapeAreaMove("AR0406",1,2,S)'))
        self.assertIn(r"~\([^,]\)EscapeArea()~ ~\1SetGlobal", g.gerar())

    def test_par_vai_para_o_lugar_dele(self):
        onde = {q: (a, x, y) for q, a, x, y, _ in g.lugares()}
        self.assertLessEqual(set(g.PAR.values()), set(onde))
        antigo = 'ActionOverride("Xzar",LeaveParty()) ActionOverride("Xzar",EscapeArea()) LeaveParty() EscapeArea()'
        novo = re.sub(r'ActionOverride\(("[^"]+"),EscapeArea\(\)\)', lambda m: g.acao_par(m[1], *onde["Xzar"]), antigo)
        a, x, y = onde["Xzar"]
        self.assertIn(f'ActionOverride("Xzar",EscapeAreaMove("{a}",{x},{y},S))', novo)
        self.assertIn('ActionOverride("Xzar",SetGlobal("KickedOut","LOCALS",1))', novo)

    def test_tabelas_de_apoio_so_citam_falas_da_tabela(self):
        falas = {f"{d}:{e}" for *_, f in g.TABELA.values() for d, v in f.items() for e in v}
        self.assertLessEqual(set(g.FECHA) | g.LACO_ACEITO | {k for k in g.PAR if ":" in k}, falas)
        self.assertLessEqual({k for k in g.PAR if ":" not in k}, {k.split(":")[0] for k in falas})


if __name__ == "__main__":
    unittest.main()
