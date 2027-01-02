import unittest
import struct
import tempfile
from pathlib import Path
import conversa_ao_protagonista as c

PC = '2 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'
VISTO = '0 0 0 0 0 0 0 1 18 0 0 0 ""OB\n'

def ac(n, alvo):
    return f'AC\n{n}OB\n{c.NADA}OB\n{alvo}OB\n{c.NADA}0 0 0 0 0"" "" AC\n'

def bl(ve=PC, *acoes):
    return f'CR\nCO\nTR\n16412 0 0 0 0 "" "" OB\n{ve}TR\nCO\nRS\nRE\n100{"".join(acoes)}RE\nRS\nCR\n'

def arq(*b):
    return "SC\n" + "".join(b) + "SC\n"

def chave_valida(pasta):
    d = b"KEY V1  "
    d += struct.pack("<IIII", 0, 0, 0, 0)  # nbif, nres, obif, ores
    (pasta / "chitin.key").write_bytes(d)

def tlk_valido(pasta):
    d = b"TLK V1  "
    d += struct.pack("<HII", 0, 0, 0)  # lingua, total, inicio
    (pasta / "dialog.tlk").write_bytes(d)

class TestLevantar(unittest.TestCase):

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)
        chave_valida(self.tmp)
        (self.tmp / "override").mkdir()
        (self.tmp / "lang" / "pt_BR").mkdir(parents=True)
        tlk_valido(self.tmp / "lang" / "pt_BR")

    def test_estrago_indice_muda_de_2_para_3(self):
        """x[2]=='qualquer' vira x[3]=='qualquer': x[3] sao os numeros (lista), nunca == 'qualquer'."""
        b = bl(PC, ac(198, PC))  # alvo [PC] -> alvo() retorna "qualquer"
        (self.tmp / "override" / "x.bcs").write_text(arq(b), encoding="latin-1")
        l = c.Leitor(self.tmp)
        r = c.levantar(l)
        self.assertEqual(r["x"][1], 1, "deve achar conversa com 'qualquer' e processar o roteiro")

    def test_estrago_condicao_invertida_de_igual_para_diferente(self):
        """x[2]=='qualquer' vira x[2]!='qualquer': inverte, so dispara quando NAO e 'qualquer'."""
        b = bl(PC, ac(198, PC))  # alvo [PC] -> "qualquer"; mutacao (diferente) nao entra
        (self.tmp / "override" / "y.bcs").write_text(arq(b), encoding="latin-1")
        l = c.Leitor(self.tmp)
        r = c.levantar(l)
        self.assertEqual(r["y"][1], 1, "deve achar conversa com 'qualquer' e processar o roteiro")

if __name__ == "__main__":
    unittest.main()
