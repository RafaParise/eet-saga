import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import origem_override as oo  # noqa: E402


def jogo_falso(pasta, recursos):
    """recursos: lista de (nome, tipo, bytes). Monta data/x.bif (BIFF V1) e chitin.key (KEY V1) minimos."""
    (pasta / "data").mkdir(parents=True)
    corpo, ents, off = b"", b"", 20 + 16 * len(recursos)
    for i, (_, tipo, b) in enumerate(recursos):
        ents += struct.pack("<IIIHH", i, off + len(corpo), len(b), tipo, 0)
        corpo += b
    (pasta / "data" / "X.BIF").write_bytes(b"BIFFV1  " + struct.pack("<III", len(recursos), 0, 20) + ents + corpo)
    nome_bif = b"data\\x.bif\0"
    obif, ores = 24, 24 + 12
    onome = ores + 14 * len(recursos)
    key = b"KEY V1  " + struct.pack("<IIII", 1, len(recursos), obif, ores)
    key += struct.pack("<IIHH", 0, onome, len(nome_bif), 0)
    for i, (n, tipo, _) in enumerate(recursos):
        key += struct.pack("<8sHI", n.encode(), tipo, (0 << 20) | i)
    (pasta / "chitin.key").write_bytes(key + nome_bif)


class Origem(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        jogo_falso(self.base / "bg2", [("CAS_M01", 4, b"som do bg2"), ("SPWI101", 0x3EE, b"magia")])
        jogo_falso(self.base / "iwd", [("CAS_M01", 4, b"som do iwd")])
        self.jogos = [("BG2", oo.Jogo(self.base / "bg2")), ("IWD", oo.Jogo(self.base / "iwd"))]
        self.ov = self.base / "override"
        self.ov.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def arq(self, nome, b):
        p = self.ov / nome
        p.write_bytes(b)
        return p

    def test_igual_ao_iwd_sem_diferenciar_maiuscula(self):
        self.assertEqual(oo.classificar(self.arq("cas_m01.WAV", b"som do iwd"), self.jogos), "igual: IWD")

    def test_difere_de_todos(self):
        self.assertEqual(oo.classificar(self.arq("CAS_M01.wav", b"outro"), self.jogos), "difere: BG2,IWD")

    def test_novo_e_tipo_desconhecido(self):
        self.assertEqual(oo.classificar(self.arq("ZZZ.wav", b"x"), self.jogos), "novo")
        self.assertEqual(oo.classificar(self.arq("a.xyz", b"x"), self.jogos), "tipo?")

    def test_tipo_certo_importa(self):
        self.assertEqual(oo.classificar(self.arq("SPWI101.spl", b"magia"), self.jogos), "igual: BG2")
        self.assertEqual(oo.classificar(self.arq("SPWI101.itm", b"magia"), self.jogos), "novo")


if __name__ == "__main__":
    unittest.main()
