#!/usr/bin/env python3
"""Testes do vale_por_escopo.py em jogos de mentira (nada do jogo de verdade)"""
import struct
import tempfile
import unittest
from pathlib import Path

import vale_por_escopo as v


def tlk(*ts):
    cab, dados = b"TLK V1  " + struct.pack("<HII", 0, len(ts), 18 + 26 * len(ts)), b""
    for t in ts:
        cab += struct.pack("<H8sIIII", 1, b"", 0, 0, len(dados), len(t))
        dados += t
    return cab + dados


def jogo(raiz, over, textos=(b"a", b"b")):
    (raiz / "override").mkdir(parents=True)
    (raiz / "lang/pt_BR").mkdir(parents=True)
    (raiz / "mod_x").mkdir()
    (raiz / "mod_x/lixo.tp2").write_text(str(raiz))
    (raiz / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 1, 0, 24) + struct.pack("<8sHI", b"SWORD", 0x3ED, 0))
    (raiz / "lang/pt_BR/dialog.tlk").write_bytes(tlk(*textos))
    for n, t in over.items():
        (raiz / "override" / n).write_text(t)
    return raiz


class Escopo(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name)
        self.antes = jogo(self.t / "antes", {"neeraj.dlg": "1", "outro.bcs": "1", "sai.itm": "1"})
        for prova, abre in {"usa": "neeraj.dlg\noutro.bcs", "nao-usa": "outro.bcs"}.items():
            (self.t / "abertos" / prova).mkdir(parents=True)
            (self.t / "abertos" / prova / "1.txt").write_text(abre)

    def pesa(self, over, **k):
        return v.pesa(self.antes, jogo(self.t / "agora", {"neeraj.dlg": "1", "outro.bcs": "1", "sai.itm": "1"} | over, **k))

    def julga(self, prova, peso, motivos=None, ja=()):
        return v.julgar(prova, peso, motivos or {}, set(ja), self.t / "abertos")[0]

    def test_igual_nao_pesa(self):
        self.assertEqual(self.pesa({}), [])

    def test_muda_derruba_so_quem_abriu(self):
        p = self.pesa({"neeraj.dlg": "2"})
        self.assertEqual(p, [("neeraj.dlg", "neeraj.dlg")])
        self.assertFalse(self.julga("usa", p))
        self.assertTrue(self.julga("nao-usa", p))

    def test_nome_novo(self):
        self.assertEqual(self.pesa({"novo.cre": "1", "sword.itm": "1", "m_novo.lua": "1"}), [("m_novo.lua", None), ("sword.itm", None)])

    def test_arquivo_que_sai(self):
        agora = jogo(self.t / "agora", {"neeraj.dlg": "1", "outro.bcs": "1"})
        self.assertEqual(v.pesa(self.antes, agora), [("sai.itm", "sai.itm")])

    def test_textos(self):
        self.assertEqual(self.pesa({}, textos=(b"a", b"b", b"c")), [])
        import shutil
        shutil.rmtree(self.t / "agora")
        self.assertEqual(self.pesa({}, textos=(b"a", b"X")), [("texto:1", None)])

    def test_motivo_so_vale_com_as_refeitas(self):
        p, m = [("m_novo.lua", None)], {"m_novo.lua": {"motivo": "x", "refazer": ["corpos"]}}
        self.assertFalse(self.julga("nao-usa", p))
        self.assertFalse(self.julga("nao-usa", p, m))
        self.assertTrue(self.julga("nao-usa", p, m, ["corpos"]))
        self.assertFalse(self.julga("usa", p, {"m_novo.lua": {"motivo": "x", "refazer": ["usa"]}}, ["usa"]))

    def test_motivo_com_asterisco(self):
        m = {"uvf*.bam": {"motivo": "x", "refazer": []}}
        self.assertTrue(self.julga("nao-usa", [("uvf0a.bam", None)], m))
        self.assertFalse(self.julga("nao-usa", [("uvam1.bam", None)], m))

    def test_sem_gravacao_repete(self):
        self.assertFalse(self.julga("nunca-gravada", []))


if __name__ == "__main__":
    unittest.main()
