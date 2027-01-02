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


def iwd_falso(raiz, falas_pt, som_da_9="FEMALE1A"):
    """IWD com 2 conjuntos (female1, mmage1), 2 falas cada, mais um bdtp que tem de ficar de fora."""
    charsnd = b"2DA V1.0\r\n-1\r\n FEMALE1 MMAGE1 BDTPAM\r\n6 0 2 4\r\n9 1 3 -1\r\n"
    lua = b"filenames_stringrefs['FEMALE1'] = {5, 2}\nfilenames_stringrefs['MMAGE1'] = {6, 2}\n"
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
    sons = ["FEMALE1B", som_da_9, "MMAGE1B", "MMAGE1A", "BDTPAMB", "", ""]
    en = ["one", "two", "three", "four", "aon", "Female 1", "Mage 1"]
    for lingua, falas in (("en_US", en), ("pt_BR", falas_pt)):
        (raiz / "lang" / lingua).mkdir(parents=True)
        (raiz / "lang" / lingua / "dialog.tlk").write_bytes(tlk(list(zip(sons, falas))))
    s = raiz / "lang/en_US/sounds"
    s.mkdir()
    for n in ("Female1a", "female1b", "mmage1a", "mmage1b", "bdtpama"):
        (s / f"{n}.wav").write_bytes(n.lower().encode())
    return raiz


PT = ["um", "[Low]dois", "três", "quatro", "aon", "Mulher 1", "Mago 1"]


class Testes(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.raiz = Path(t.name)
        (self.raiz / "iwd").mkdir()
        self.iwd = iwd_falso(self.raiz / "iwd", PT)

    def blocos_strref(self, plano):
        return [l for l in V.tp2(plano).splitlines() if l.startswith("OUTER_SET r")]

    def test_tp2_primeira_fala_recebe_strref_1000(self):
        plano = V.planejar(self.iwd)
        self.assertEqual(self.blocos_strref(plano)[0], "OUTER_SET r6 = RESOLVE_STR_REF(@1000)")

    def test_tp2_segunda_fala_recebe_strref_1001(self):
        plano = V.planejar(self.iwd)
        self.assertEqual(self.blocos_strref(plano)[1], "OUTER_SET r9 = RESOLVE_STR_REF(@1001)")


if __name__ == "__main__":
    unittest.main()
