import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campos_fichas as F  # noqa: E402

TAB = {"raca": {0, 1}, "classe": {0, 2}, "sexo": {0, 1, 2}, "tendencia": {0, 0x22}}
TEM = {"bcs": {"wtasight"}, "bs": set(), "dlg": {"imoen"}, "bmp": {"nimoens"}}


def ficha():
    d = bytearray(0x2D4)
    struct.pack_into("<ii", d, 8, 1, 1)
    struct.pack_into("<HH", d, 0x24, 8, 8)
    d[0x270:0x276] = bytes((255, 1, 1, 2, 0, 2))
    d[0x27B] = 0x22
    for p in (0x238, 0x23A, 0x23B, 0x23C, 0x23D, 0x23E):
        d[p] = 10
    d[0x54:0x59] = b"\x0a" * 5
    struct.pack_into("<i", d, 0xA4 + 4 * 74, 1)
    d[0x2CC:0x2D1] = b"IMOEN"
    return d


def ver(d, **k):
    return [c for c, _ in F.examinar(bytes(d), TAB, TEM, lambda n: "x" if n == 1 else "", **k)]


class TestExaminarMutantes(unittest.TestCase):
    def test_ficha_boa(self):
        assert ver(ficha(), recrutavel=True) == []

    def test_atributos_offset_errado_linha66(self):
        d = ficha()
        d[0x23A] = 0
        d[571] = 10
        self.assertIn("atributos", ver(d, recrutavel=True))

    def test_protecao_valor_retornado_linha70(self):
        d = ficha()
        d[0x54:0x59] = bytes(5)
        d[0x59] = 0xFF
        resultado = F.examinar(bytes(d), TAB, TEM, lambda n: "x" if n == 1 else "", recrutavel=True)
        protecao = [v for c, v in resultado if c == "protecao"]
        self.assertEqual(len(protecao), 1)
        self.assertEqual(len(protecao[0]), 5)

    def test_roteiro_offset_errado_linha71(self):
        d = ficha()
        for p in (0x248, 0x250, 0x258, 0x260, 0x268):
            d[p:p+8] = b"\0" * 8
        d[0x260:0x268] = b"WTASIGHT"
        self.assertNotIn("roteiro", ver(d, recrutavel=True))

    def test_motivo_por_prefixo(self):
        self.assertEqual(F.motivo({"nome": {"uv*": "nosso"}}, "nome", "uvx"), "nosso")
        self.assertIsNone(F.motivo({}, "nome", "uvx"))


if __name__ == "__main__":
    unittest.main()
