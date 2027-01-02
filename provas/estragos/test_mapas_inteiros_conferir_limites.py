"""Testes que detectam estragos no leitor de mapas"""
import struct
import tempfile
import unittest
from pathlib import Path

import mapas_inteiros as m


def are(wed):
    return b"AREAV1.0" + wed.ljust(8, b"\0")


def wed(tis, ladrilho):
    return b"WED V1.3" + struct.pack("<6I", 1, 0, 32, 0, 0, 0) + struct.pack("<HH8sIII", 1, 1, tis.ljust(8, b"\0"), 0, 56, 66) + struct.pack("<HHhI", 0, 1, -1, 0) + struct.pack("<H", ladrilho)


def tis(*paginas):
    return b"TIS V1  " + struct.pack("<4I", len(paginas), 12, 24, 64) + b"".join(struct.pack("<iii", p, 0, 0) for p in paginas)


class TestEstrago2NomeMapaLongo(unittest.TestCase):
    def test_nome_mapa_mais_de_8_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            o = tmp_path / "override"
            o.mkdir()
            (tmp_path / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<4I", 0, 0, 24, 24))
            nome_mapa = b"mapanome12345"
            (o / "test0001.are").write_bytes(are(nome_mapa))
            (o / "mapanome12345.wed").write_bytes(wed(b"mapanome12345", 1))
            (o / "mapanome12345.tis").write_bytes(tis(0))
            ruins, mistura, total = m.conferir(m.Mapas(tmp_path))
            self.assertIn("sem o mapa", str(ruins), "Deveria achar o WED com nome longo")


class TestEstrago3PaginaZeroSemPvrz(unittest.TestCase):
    def test_pagina_zero_sem_pvrz_falta(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            o = tmp_path / "override"
            o.mkdir()
            (tmp_path / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<4I", 0, 0, 24, 24))
            (o / "test0001.are").write_bytes(are(b"test0001"))
            (o / "test0001.wed").write_bytes(wed(b"test0001", 1))
            # TIS com pagina 0, SEM o .pvrz correspondente
            (o / "test0001.tis").write_bytes(tis(0))
            ruins, mistura, total = m.conferir(m.Mapas(tmp_path))
            # Com >= 0: pagina 0 esta em paginas, onde[0] = None, falta = [0]
            # Com >= 1: pagina 0 nao esta em paginas, onde = {}, falta = []
            self.assertIn("faltam as paginas", str(ruins), "Pagina 0 deveria ser contabilizada como falta")


class TestEstrago4DivisorPorZero(unittest.TestCase):
    def test_tis_b_zero_ladrilho_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            o = tmp_path / "override"
            o.mkdir()
            (tmp_path / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<4I", 0, 0, 24, 24))
            (o / "test0001.are").write_bytes(are(b"test0001"))
            # WED com ladrilho 0 (maior = 0)
            (o / "test0001.wed").write_bytes(wed(b"test0001", 0))
            # TIS com b=0 (tamanho do ladrilho zero)
            tis_data = b"TIS V1  " + struct.pack("<4I", 0, 0, 24, 64)
            (o / "test0001.tis").write_bytes(tis_data)
            ruins, mistura, total = m.conferir(m.Mapas(tmp_path))
            # Com if b else 0: q = 0, maior(0) >= 0 = True, reporta "tem 0 ladrilhos"
            # Com if b else 1: q = 1, maior(0) >= 1 = False, nao reporta
            self.assertIn("tem 0 ladrilhos", str(ruins), "Deveria reportar 0 ladrilhos quando b=0")


if __name__ == "__main__":
    unittest.main()
