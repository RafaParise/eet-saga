"""Provas de estragos na funcao pedidos"""
import struct
import unittest

import mapas_inteiros as m


def _wed(tamanho=300):
    return bytearray(b"\x00" * tamanho)


def _cabecalho(w, n=1, o=32):
    w[0:8] = b"WED V1.3"
    struct.pack_into("<6I", w, 8, n, 0, o, 0, 0, 0)


def _camada(w, c, wd, h, ts, extra=0, tm=0, tl=0):
    struct.pack_into("<HH8sIII", w, c, wd, h, ts.ljust(8, b"\0"), extra, tm, tl)


def _ladrilho(w, c, ini, q, porta):
    struct.pack_into("<HHhI", w, c, ini, q, porta, 0)


def _u16(w, c, valor):
    struct.pack_into("<H", w, c, valor)


class TestesPedidos(unittest.TestCase):

    def test_linha82_nome_de_oito_caracteres_le_byte_extra(self):
        w = _wed(80)
        _cabecalho(w)
        _camada(w, 32, 1, 1, b"ABCDEFGH", extra=1, tm=56, tl=70)
        _ladrilho(w, 56, 0, 1, -1)
        _u16(w, 70, 5)
        self.assertEqual(m.pedidos(bytes(w)), [("abcdefgh", 5)])

    def test_linha83_ts_vazio_com_area_nao_pula(self):
        w = _wed(80)
        _cabecalho(w)
        _camada(w, 32, 1, 1, b"\0\0\0\0\0\0\0\0", extra=0, tm=56, tl=70)
        _ladrilho(w, 56, 0, 1, -1)
        _u16(w, 70, 5)
        self.assertEqual(m.pedidos(bytes(w)), [])

    def test_linha88_segundo_ladrilho_usa_tm_menos_dez(self):
        w = _wed(300)
        _cabecalho(w)
        _camada(w, 32, 2, 1, b"TIS001\0\0", extra=0, tm=100, tl=200)
        _ladrilho(w, 90, 0, 1, 99)   # lido pela estragada em tm - 10 (i=1)
        _ladrilho(w, 100, 0, 1, -1)  # i=0
        _ladrilho(w, 110, 0, 1, -1)  # i=1
        _u16(w, 200, 5)              # conteudo dos ladrilhos (tl + 2*(0+0))
        self.assertEqual(m.pedidos(bytes(w)), [("tis001", 5)])

    def test_linha89_ini_um_desvia_dois_para_tres(self):
        w = _wed(300)
        _cabecalho(w)
        _camada(w, 32, 1, 1, b"TIS002\0\0", extra=0, tm=100, tl=200)
        _ladrilho(w, 100, 1, 1, -1)  # ini=1, q=1
        _u16(w, 202, 10)             # certa: tl + 2*(1+0) = 202
        self.assertEqual(m.pedidos(bytes(w)), [("tis002", 10)])


if __name__ == "__main__":
    unittest.main()
