#!/usr/bin/env python3
"""Testes do refazer_eet.py com pastas falsas (no btrfs do home, porque a foto usa reflink) e um weidu falso."""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refazer_eet as R  # noqa: E402


def montar(raiz, com_bg1ub=True):
    base, bg2 = raiz / "EET", raiz / "BG2"
    bgee = base / "bgee"
    bgee.mkdir(parents=True)
    log = "// log\n~DLCMERGER/DLCMERGER.TP2~ #0 #1 // x\n"
    if com_bg1ub:
        log += "~BG1UB/BG1UB.TP2~ #0 #0 // Ice Island Level Two Restoration: v17.1\n"
    (bgee / "WeiDU.log").write_text(log)
    (bgee / "cdtweaks").mkdir()
    (bgee / "EET.tp2").write_text("sobra")
    eet = base / "eet"
    eet.mkdir()
    (eet / "WeiDU.log").write_text("~EET/EET.TP2~ #0 #0 // EET core: v15.0\n")
    (eet / "marca-v1").write_text("v1")
    bg2.mkdir()
    (bg2 / "chitin.key").write_text("k")
    (bg2 / "BaldursGateII").write_text("elf")
    inst = base / "_instaladores"
    (inst / "weidu/WeiDU-Linux").mkdir(parents=True)
    (inst / "weidu/WeiDU-Linux/weidu").write_text("#!/bin/sh\n")
    for origem in R.MODS_COPIAR.values():
        (inst / origem).mkdir(parents=True)
    return base, bg2


def weidu_falso(chamadas):
    """Imita o WeiDU: grava no WeiDU.log da pasta o componente pedido."""
    def executar(cmd, cwd, log):
        chamadas.append(cmd)
        # Como o WeiDU 251: --force-install pede UM numero logo depois; --force-install-list engole o resto
        # e quebra no nome do .tp2 (erro real de 20/12/2026).
        if "--force-install-list" in cmd:
            return 2
        for i, a in enumerate(cmd):
            if a == "--force-install" and not cmd[i + 1].isdigit():
                return 2
        if "eefixpack/setup-eefixpack.tp2" in cmd:
            with open(Path(cwd) / "WeiDU.log", "a") as f:
                f.write("~EEFIXPACK/SETUP-EEFIXPACK.TP2~ #0 #0 // a\n~EEFIXPACK/SETUP-EEFIXPACK.TP2~ #0 #2 // b\n")
        elif "EET/EET.tp2" in cmd:
            with open(Path(cwd) / "WeiDU.log", "a") as f:
                f.write("~EET/EET.TP2~ #0 #0 // EET core: v15.0\n")
        return 0
    return executar


class Testes(unittest.TestCase):
    def setUp(self):
        cache = Path.home() / ".cache"
        cache.mkdir(exist_ok=True)
        self._tmp = tempfile.TemporaryDirectory(dir=cache)
        self.raiz = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_simulacao_nao_muda_nada(self):
        base, bg2 = montar(self.raiz)
        antes = sorted(p.relative_to(self.raiz) for p in self.raiz.rglob("*"))
        with redirect_stdout(io.StringIO()):
            cod = R.main(["--base", str(base), "--bg2", str(bg2), "--minimo-gb", "0"])
        self.assertEqual(cod, 0)
        self.assertEqual(antes, sorted(p.relative_to(self.raiz) for p in self.raiz.rglob("*")))

    def test_recusa_sem_bg1ub_e_com_bg2_modado(self):
        base, bg2 = montar(self.raiz, com_bg1ub=False)
        (bg2 / "WeiDU.log").write_text("~EET/EET.TP2~ #0 #0 // x\n")
        erros = R.conferir(base, bg2, 0, {})
        self.assertTrue(any("BG1UB" in e for e in erros))
        self.assertTrue(any("original" in e for e in erros))

    def test_aplicar_completo_idempotente_e_desfazer(self):
        base, bg2 = montar(self.raiz)
        chamadas = []
        reg = {}
        with redirect_stdout(io.StringIO()):
            cod = R.aplicar(base, bg2, reg, executar=weidu_falso(chamadas))
        self.assertEqual(cod, 0)
        eet = base / "eet"
        self.assertFalse((eet / "marca-v1").exists())
        self.assertTrue((Path(reg["eet_v1"]) / "marca-v1").is_file())
        self.assertEqual((eet / "bgee_dir.txt").read_text(), str(base / "bgee"))
        self.assertIn("EET/EET.TP2~ #0 #0", R.ler_log(eet))
        self.assertFalse((base / "bgee/cdtweaks").exists())
        self.assertEqual(sorted(reg["sobras"]["itens"]), ["EET.tp2", "cdtweaks"])
        self.assertEqual(len(chamadas), 4)  # fixpack, EET, musica, teste
        # rodar de novo: nao reinstala fixpack nem EET
        chamadas.clear()
        with redirect_stdout(io.StringIO()):
            R.aplicar(base, bg2, R.ler_registro(base), executar=weidu_falso(chamadas))
        self.assertEqual(len(chamadas), 2)
        with redirect_stdout(io.StringIO()):
            R.desfazer(base, R.ler_registro(base))
        self.assertTrue((eet / "marca-v1").is_file())
        self.assertTrue((base / "bgee/cdtweaks").is_dir())
        self.assertFalse((base / R.REGISTRO).exists())

    def test_normaliza_so_texto(self):
        raiz = self.raiz / "mod"
        (raiz / "lib").mkdir(parents=True)
        (raiz / "lib/macros.tph").write_bytes(b'STR_EQ "SC\r\nCR\r\nCO"\r\n')
        (raiz / "x.TRA").write_bytes(b"@1 = ~a~\r\n")
        binario = b"\x1aE\xdf\xa3\r\n\x00\r\n"
        (raiz / "BGINTRO.wbm").write_bytes(binario)
        (raiz / "ACT01.bcs").write_bytes(b"SC\r\nCR\r\n")
        mudados = R.normalizar_texto(raiz)
        self.assertEqual(sorted(mudados), ["lib/macros.tph", "x.TRA"])
        self.assertEqual((raiz / "lib/macros.tph").read_bytes(), b'STR_EQ "SC\nCR\nCO"\n')
        self.assertEqual((raiz / "BGINTRO.wbm").read_bytes(), binario)
        self.assertEqual((raiz / "ACT01.bcs").read_bytes(), b"SC\r\nCR\r\n")
        self.assertEqual(R.normalizar_texto(raiz), [])  # idempotente

    def test_scripts_vazios_conhecidos_nao_reprovam(self):
        log = self.raiz / "w.log"
        vazios = "".join(f"Ignoring weidu_external/temp/EET/patch/bcs/{n}.BCS...\n" for n in R.BCS_VAZIOS)
        log.write_text(vazios)
        self.assertEqual(len(R.BCS_VAZIOS), 24)
        self.assertEqual(R.scripts_ignorados(log), 0)
        log.write_text(vazios + "Ignoring weidu_external/temp/EET/patch/bcs/ACT01.BCS...\n")
        self.assertEqual(R.scripts_ignorados(log), 1)

    def test_scripts_ignorados_reprovam_e_avisos_passam(self):
        base, bg2 = montar(self.raiz)

        def weidu(ignorar, codigo):
            base_exec = weidu_falso([])

            def executar(cmd, cwd, log):
                cod = base_exec(cmd, cwd, log)
                if "EET/EET.tp2" in cmd:
                    Path(log).write_text("Ignoring weidu_external/temp/EET/patch/bcs/ACT01.BCS...\n" * ignorar)
                    return codigo
                return cod
            return executar
        with redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as e:
                R.aplicar(base, bg2, {}, executar=weidu(5, 3))
        self.assertIn("5 script", str(e.exception))
        reg = R.ler_registro(base)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(R.recomecar(base, reg), 0)
        self.assertFalse((base / "eet").exists())
        self.assertNotIn("copiado", R.ler_registro(base))
        self.assertTrue(any(p.name.startswith("eet-recomecado-") for p in (base / "_fotos").iterdir()))
        with redirect_stdout(io.StringIO()):
            cod = R.aplicar(base, bg2, R.ler_registro(base), executar=weidu(0, 3))
        self.assertEqual(cod, 0)

    def test_falha_do_weidu_para_e_guarda_o_ponto(self):
        base, bg2 = montar(self.raiz)
        reg = {}
        with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            R.aplicar(base, bg2, reg, executar=lambda cmd, cwd, log: 1)
        salvo = R.ler_registro(base)
        self.assertTrue(salvo.get("copiado") and salvo.get("preparado"))


if __name__ == "__main__":
    unittest.main()
