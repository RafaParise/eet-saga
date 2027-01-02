import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vozes_jogador as V


def tlk(falas):
    ent, txt = b"", b""
    for som, t in falas:
        t = t.encode()
        ent += struct.pack("<H8sIIII", 3, som.encode(), 0, 0, len(txt), len(t))
        txt += t
    return b"TLK V1  \0\0" + struct.pack("<II", len(falas), 18 + len(ent)) + ent + txt


def iwd_para_tra(raiz, falas_pt, lingua="pt_BR"):
    """IWD mínimo para tra: dialog.tlk na língua, chitin.key + bif com BGEE."""
    charsnd = b"2DA V1.0\r\n-1\r\n FEMALE1 MMAGE1 BDTPAM\r\n6 0 2 4\r\n9 1 3 -1\r\n"
    lua = b"filenames_stringrefs['FEMALE1'] = {5, 2}\n"
    dados = [(b"CHARSND", 0x3F4, charsnd), (b"BGEE", 0x409, lua)]
    pos = 20 + 16 * 2
    tab, corpo = b"", b""
    for i, (_, t, d) in enumerate(dados):
        tab += struct.pack("<IIIHH", i, pos + len(corpo), len(d), t, 0)
        corpo += d
    (raiz / "data").mkdir()
    (raiz / "data/DEFAULT.bif").write_bytes(b"BIFFV1  " + struct.pack("<III", 2, 0, 20) + tab + corpo)
    nome = b"data\\default.bif\0"
    k = b"KEY V1  " + struct.pack("<IIII", 1, 2, 24, 36) + struct.pack("<IIHH", 0, 64, len(nome), 1)
    k += b"".join(struct.pack("<8sHI", n, t, i) for i, (n, t, _) in enumerate(dados))
    (raiz / "chitin.key").write_bytes(k + nome)
    sons = ["FEMALE1B", "FEMALE1A", "", "", "", "", ""]
    en = ["one", "two", "three", "four", "aon", "Female 1", "Mage 1"]
    for lg, falas in (("en_US", en), (lingua, falas_pt)):
        (raiz / "lang" / lg).mkdir(parents=True)
        (raiz / "lang" / lg / "dialog.tlk").write_bytes(tlk(list(zip(sons, falas))))
    return raiz


PT = ["um", "[Low]dois", "três", "quatro", "aon", "Mulher 1", "Mago 1"]


def plano_uma_fala():
    return [("female1", "iwfeml1", {}, {6: (0, "b")})]


def plano_duas_falas():
    return [("female1", "iwfeml1", {}, {6: (0, "b"), 9: (1, "a")})]


class Testes(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.raiz = Path(t.name)
        (self.raiz / "iwd").mkdir()
        self.iwd = iwd_para_tra(self.raiz / "iwd", PT)

    def test_tra_cabecalho_pt_br_diz_vozes_de_jogador(self):
        """Língua pt_BR põe 'Vozes de jogador do Icewind Dale' no cabeçalho @1."""
        tra = V.tra(plano_uma_fala(), self.iwd, "pt_BR")
        self.assertIn("@1 = ~Vozes de jogador do Icewind Dale~", tra)

    def test_tra_primeira_fala_numerada_em_1000(self):
        """A primeira fala recebe @1000 (não @1001)."""
        tra = V.tra(plano_uma_fala(), self.iwd, "pt_BR")
        self.assertIn("@1000 = ~~~~~um~~~~~ [IWFEML1B]", tra)

    def test_tra_segunda_fala_numerada_em_1001(self):
        """A segunda fala recebe @1001 (não @1002)."""
        tra = V.tra(plano_duas_falas(), self.iwd, "pt_BR")
        self.assertIn("@1001 = ~~~~~dois~~~~~ [IWFEML1A]", tra)


if __name__ == "__main__":
    unittest.main()
