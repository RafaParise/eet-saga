#!/usr/bin/env python3
"""Testes do bgee_ptbr.py com pastas falsas (no btrfs do home, por causa do reflink) e um weidu falso."""
import io
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bgee_ptbr as B  # noqa: E402
import traduzir_mods  # noqa: E402

FIXPACK = "~EEFIXPACK/SETUP-EEFIXPACK.TP2~ #0 #0 // Core Fixes: Beta 2\n~EEFIXPACK/SETUP-EEFIXPACK.TP2~ #0 #2 // Text\n"
TP2 = "BACKUP ~x~\nLANGUAGE ~English~ ~english~ ~bg1ub/tra/english/setup.tra~\n\nBEGIN ~a~\n"


def tlk(arquivo, n):
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_bytes(b"TLK V1  " + b"\0\0" + struct.pack("<I", n) + b"\0" * 4)


def montar(raiz):
    base = raiz / "EET"
    foto = base / "_fotos/bgee-ANTES-BG1UB"
    (foto / "EEFixpack").mkdir(parents=True)
    (foto / "EEFixpack/setup-eefixpack.tp2").write_text("x")
    (foto / "bg1ub").mkdir()
    (foto / "bg1ub/bg1ub.tp2").write_text(TP2)
    (foto / "weidu").write_text("#!/bin/sh\n")
    (foto / "weidu.conf").write_text("lang_dir = en_US\n")
    (foto / "WeiDU.log").write_text("~DLCMERGER/DLCMERGER.TP2~ #0 #1 // Merge\n" + FIXPACK)
    tlk(foto / "lang/en_US/dialog.tlk", 108)
    tlk(foto / "lang/pt_BR/dialog.tlk", 100)
    bgee = base / "bgee"
    bgee.mkdir()
    (bgee / "WeiDU.log").write_text("~BG1UB/BG1UB.TP2~ #0 #0 // a\n~BG1UB/BG1UB.TP2~ #0 #11 // b\n")
    saida = raiz / "saida"
    (saida / "bg1ub/pt_br").mkdir(parents=True)
    (saida / "bg1ub/pt_br/setup.tra").write_text("@1 = ~oi~\n")
    return base, saida


def weidu_falso(chamadas, mexer_pt=False):
    """Imita o WeiDU 251 no WeiDU.log e no dialog.tlk."""
    def executar(cmd, cwd, log):
        chamadas.append(cmd)
        if "--force-install-list" in cmd:
            return 2
        wlog = Path(cwd) / "WeiDU.log"
        texto = wlog.read_text()
        if "--force-uninstall" in cmd:
            # como o WeiDU real: tira a linha e deixa um comentario com o nome do mod; o TLK nao encolhe
            linhas = ["// Recently Uninstalled: " + x if x.startswith("~EEFIXPACK") else x for x in texto.splitlines(True)]
            wlog.write_text("".join(linhas))
            if mexer_pt:
                tlk(Path(cwd) / "lang/pt_BR/dialog.tlk", 101)
            return 0
        lingua = cmd[cmd.index("--language") + 1]
        nums = [cmd[i + 1] for i, a in enumerate(cmd) if a == "--force-install"]
        tp2 = "EEFIXPACK/SETUP-EEFIXPACK.TP2" if "setup-eefixpack" in cmd[-1] else "BG1UB/BG1UB.TP2"
        wlog.write_text(texto + "".join(f"~{tp2}~ #{lingua} #{n} // x\n" for n in nums))
        return 0
    return executar


class Testes(unittest.TestCase):
    def setUp(self):
        cache = Path.home() / ".cache"
        cache.mkdir(exist_ok=True)
        self._tmp = tempfile.TemporaryDirectory(dir=cache)
        self.raiz = Path(self._tmp.name)
        self.base, saida = montar(self.raiz)
        self._p = mock.patch.object(traduzir_mods, "SAIDA", saida)
        self._p.start()

    def tearDown(self):
        self._p.stop()
        self._tmp.cleanup()

    def test_simulacao_nao_muda_nada(self):
        antes = sorted(p.relative_to(self.raiz) for p in self.raiz.rglob("*"))
        with redirect_stdout(io.StringIO()):
            self.assertEqual(B.main(["--base", str(self.base)]), 0)
        self.assertEqual(antes, sorted(p.relative_to(self.raiz) for p in self.raiz.rglob("*")))

    def test_aplicar_monta_em_ptbr_sem_tocar_a_foto(self):
        chamadas = []
        with redirect_stdout(io.StringIO()):
            cod = B.aplicar(self.base, self.base / "_fotos/bgee-ANTES-BG1UB", {}, weidu_falso(chamadas))
        self.assertEqual(cod, 0)
        pt = self.base / "bgee-pt"
        self.assertEqual(B.lang_dir(pt), "pt_BR")
        self.assertEqual(B.idiomas_por_componente(B.ler_log(pt), "BG1UB/BG1UB.TP2"), {0: 1, 11: 1})
        self.assertEqual(B.componentes(B.ler_log(pt), "EEFIXPACK/SETUP-EEFIXPACK.TP2"), [0])
        self.assertTrue((pt / "bg1ub/tra/pt_br/setup.tra").is_file())
        foto = self.base / "_fotos/bgee-ANTES-BG1UB"
        self.assertIn("#0 #2", B.ler_log(foto))
        self.assertEqual(B.lang_dir(foto), "en_US")
        self.assertNotIn(traduzir_mods.MARCA, (foto / "bg1ub/bg1ub.tp2").read_text())
        self.assertTrue(all("--force-install-list" not in c and "--use-lang" in c for c in chamadas[1:]))
        # idempotente: de novo nao chama o weidu
        n = len(chamadas)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(B.aplicar(self.base, foto, B.ler_registro(self.base), weidu_falso(chamadas)), 0)
        self.assertEqual(len(chamadas), n)

    def test_para_se_o_tlk_ptbr_muda_ao_tirar_o_fixpack(self):
        with redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                B.aplicar(self.base, self.base / "_fotos/bgee-ANTES-BG1UB", {}, weidu_falso([], mexer_pt=True))
        self.assertFalse((self.base / "bgee-pt").exists())

    def test_ingles_suspeito(self):
        f = self.raiz / "d.tlk"
        textos = ["Devour brain", "Do not disturb the meditations of the holy.", "Você... vai... pagar...",
                  "Are you always this courteous to strangers?"]
        corpo, entradas, pos = b"", b"", 0
        for t in textos:
            b = t.encode()
            entradas += struct.pack("<H", 1) + b"\0" * 16 + struct.pack("<II", pos, len(b))
            corpo += b
            pos += len(b)
        f.write_bytes(b"TLK V1  \0\0" + struct.pack("<II", len(textos), 18 + 26 * len(textos)) + entradas + corpo)
        self.assertEqual([i for i, _ in B.ingles_suspeito(f, 0)], [1, 3])
        self.assertEqual(B.ingles_suspeito(f, 2), [(3, textos[3])])

    def test_numero_ptbr_e_o_ultimo_language(self):
        tp2 = self.raiz / "t.tp2"
        tp2.write_text("LANGUAGE ~a~\n\nLANGUAGE ~b~\n\n" + traduzir_mods.MARCA + "\nLANGUAGE ~P~\n\nBEGIN ~x~\n")
        self.assertEqual(B.numero_ptbr(tp2), 2)

    def test_desfazer_guarda_em_fotos(self):
        with redirect_stdout(io.StringIO()):
            B.aplicar(self.base, self.base / "_fotos/bgee-ANTES-BG1UB", {}, weidu_falso([]))
            B.main(["--base", str(self.base), "--desfazer"])
        self.assertFalse((self.base / "bgee-pt").exists())
        self.assertEqual(len(list((self.base / "_fotos").glob("bgee-pt-desfeito-*"))), 1)
        self.assertFalse((self.base / B.REGISTRO).exists())


if __name__ == "__main__":
    unittest.main()
