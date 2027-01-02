import io
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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


class OrigemNovo(unittest.TestCase):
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

    def _saida(self, argv):
        with patch("sys.stdout", new_callable=io.StringIO) as buf:
            oo.principal(argv)
        return buf.getvalue()

    def test_sem_data_processa_arquivo(self):
        # sem --data, a linha certa processa; a estragada (linha 118) pula tudo
        self.arq("cas_m01.WAV", b"som do iwd")
        saida = self._saida([
            "--ref", "BG2=" + str(self.base / "bg2"),
            "--ref", "IWD=" + str(self.base / "iwd"),
            str(self.ov),
        ])
        self.assertIn("cas_m01.WAV", saida)

    def test_nome_filtra_apenas_cas(self):
        # --nome cas_* so deixa passar o cas; a estragada (linha 120) pula tudo
        self.arq("cas_m01.WAV", b"som do iwd")
        self.arq("outro.wav", b"x")
        saida = self._saida([
            "--ref", "BG2=" + str(self.base / "bg2"),
            "--ref", "IWD=" + str(self.base / "iwd"),
            "--nome", "cas_*",
            str(self.ov),
        ])
        self.assertIn("cas_m01.WAV", saida)
        self.assertNotIn("outro.wav", saida)

    def test_contagem_positiva_no_resumo(self):
        # um arquivo igual gera contagem 1; a estragada (linha 123) zera/negativa
        self.arq("cas_m01.WAV", b"som do iwd")
        saida = self._saida([
            "--ref", "BG2=" + str(self.base / "bg2"),
            "--ref", "IWD=" + str(self.base / "iwd"),
            str(self.ov),
        ])
        self.assertIn("= 1", saida)


if __name__ == "__main__":
    unittest.main()
