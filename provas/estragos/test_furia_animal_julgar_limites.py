"""test_novo.py - Provas que pegam estragos na função julgar."""
import struct
import unittest

import furia_animal as p


def _efeito(op, p1=0, p2=0, s=0, ma=0, mi=0, recurso=b""):
    """Monta um efeito de 0x30 bytes conforme o layout lido por efeitos()."""
    buf = bytearray(0x30)
    struct.pack_into("<H", buf, 0, op)
    struct.pack_into("<iI", buf, 4, p1, p2)
    struct.pack_into("<I", buf, 14, s)
    buf[18] = ma
    buf[19] = mi
    rec = recurso[:8].ljust(8, b"\0")
    buf[0x14:0x1C] = rec
    return bytes(buf)


def _spl_com_efeitos(efeitos, strref=1):
    """Monta um .spl mínimo com os efeitos dados."""
    fo = 0x72  # Tamanho padrão mínimo de header .spl
    header = bytearray(fo)
    struct.pack_into("<I", header, 0x6A, fo)  # offset dos efeitos
    struct.pack_into("<i", header, 0x50, strref)  # strref do nome
    return bytes(header) + b"".join(efeitos)


class LeitorMock:
    """Leitor que devolve bytes controlados para nomes específicos."""
    def __init__(self, arquivos):
        self.arquivos = {k.lower(): v for k, v in arquivos.items()}

    def nomes(self, ext):
        return sorted(k for k in self.arquivos if k.endswith("." + ext))

    def ler(self, nome, ext):
        return self.arquivos.get(f"{nome.lower()}.{ext}", b"")

    def txt(self, i):
        # strref 1 = "loucura furiosa", 2 = "outro texto"
        return {1: "loucura furiosa", 2: "outro texto"}.get(i, "")


class TestJulgarEstragos(unittest.TestCase):
    """Cada test_ prova um estrago específico."""

    def test_estrago_op_333_vs_334(self):
        """Linha 43: op 333 correto vs 334 estragado.
        Entrada: efeito 333 com (p1=15, s=6). Correto acha, estragado (procurando 334) não acha.
        """
        # Spell principal com efeito 333 correto
        spl = _spl_com_efeitos([
            _efeito(333, p1=15, s=6),  # sorteio 15x, 6s
        ])
        # Spell "b" com loucura correta
        spl_b = _spl_com_efeitos([
            _efeito(3, p2=1, s=6, ma=5, mi=0),  # loucura original
        ])
        leitor = LeitorMock({
            "testa.spl": spl,
            "testab.spl": spl_b,
        })
        erros = p.julgar(leitor, "testa")
        self.assertEqual(erros, [], "Com efeito 333 correto, não deve haver erros")

    def test_estrago_mi_loucura_0_vs_1(self):
        """Linha 48: mi=0 correto vs mi=1 estragado.
        Entrada: loucura com mi=0. Correto aceita, estragado exige mi=1 e reclama.
        """
        spl = _spl_com_efeitos([
            _efeito(333, p1=15, s=6),
        ])
        # mi=0 (correto), estragado espera mi=1
        spl_b = _spl_com_efeitos([
            _efeito(3, p2=1, s=6, ma=5, mi=0),
        ])
        leitor = LeitorMock({
            "testb.spl": spl,
            "testbb.spl": spl_b,
        })
        erros = p.julgar(leitor, "testb")
        self.assertEqual(erros, [], "Com mi=0 na loucura, não deve haver erros")

    def test_estrago_texto_loucura_in_vs_not_in(self):
        """Linha 50: 'not in' correto vs 'in' estragado.
        Entrada: texto CONTÉM 'loucura furiosa'. Correto passa, estragado inverte e falha.
        """
        spl = _spl_com_efeitos([
            _efeito(333, p1=15, s=6),
        ], strref=1)  # strref 1 = "loucura furiosa"
        spl_b = _spl_com_efeitos([
            _efeito(3, p2=1, s=6, ma=5, mi=0),
        ])
        leitor = LeitorMock({
            "testc.spl": spl,
            "testcb.spl": spl_b,
        })
        erros = p.julgar(leitor, "testc")
        self.assertEqual(erros, [], "Com texto 'loucura furiosa', não deve haver erros")

    def test_estrago_arquivo_b_nao_existe(self):
        """Linha 45-47: n+'b' correto vs n-'b' estragado (TypeError).
        Entrada: spell principal OK, mas arquivo 'b' NÃO existe.
        Correto detecta 'nunca ha loucura'. Estragado crasha antes (TypeError).
        """
        spl = _spl_com_efeitos([
            _efeito(333, p1=15, s=6),
        ])
        leitor = LeitorMock({
            "testd.spl": spl,
            # testdb.spl NÃO existe
        })
        erros = p.julgar(leitor, "testd")
        self.assertIn("testdb nao existe: nunca ha loucura", erros)


if __name__ == "__main__":
    unittest.main()
