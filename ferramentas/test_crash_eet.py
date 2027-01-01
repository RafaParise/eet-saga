import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crash_eet as c

INFO = """       Signal: 11 (SEGV)
     Hostname: maquina-x
                Stack trace of thread 7:
                #0  0x0000557b00ee5773 {topo} (BaldursGateII + 0x56f773)
                #1  0x0000557b00f22d81 _ZN7CChitin7WinMainEv (BaldursGateII + 0x5acd81)

                Stack trace of thread 8:
                #0  0x00007f6f85003342 outra (libc.so.6 + 0xf6342)
"""


class Crash(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name)
        self.jogo, self.crashes, self.logs = self.t / "eet", self.t / "crashes", self.t / "logs"
        self.jogo.mkdir()
        (self.jogo / "WeiDU.log").write_text("// x\n~A/A.TP2~ #0 #1 // um\n~B/B.TP2~ #0 #2 // dois\n")
        m = mock.patch.object(c, "rodar", return_value="")  # nada de notify-send nem coredumpctl de verdade
        m.start()
        self.addCleanup(m.stop)

    def lista(self, exe=None):
        return json.dumps([{"time": 1797899843000000, "pid": 7, "sig": 11, "exe": str(exe or self.jogo / "BaldursGateII")},
                           {"time": 1797899843000000, "pid": 9, "sig": 11, "exe": "/usr/bin/outro"}])

    def coletar(self, topo):
        return c.coletar(self.crashes, self.logs, listar=self.lista, info=lambda _p: INFO.format(topo=topo))

    def test_queda_vira_relatorio_uma_vez_so(self):
        self.logs.mkdir()
        (self.logs / "jogo-1-7.log").write_text("carregando BG2600\n")
        self.assertEqual(self.coletar("_ZN8CGameAI3RunEv"), 1)
        self.assertEqual(self.coletar("_ZN8CGameAI3RunEv"), 0)
        md = next(self.crashes.glob("*.md")).read_text()
        for x in ("CGameAI", "carregando BG2600", "2 componentes", "B/B.TP2"):
            self.assertIn(x, md)
        self.assertNotIn("outra (libc", md)
        self.assertNotIn("maquina-x", md)
        self.assertEqual(c.pendentes(self.crashes), 1)

    def test_sem_tela_conta_mas_nao_vira_pendencia(self):
        self.assertEqual(self.coletar("_Z11DrawInit_GLPv"), 0)
        self.assertEqual(list(self.crashes.glob("*.md")), [])
        self.assertEqual(c.pendentes(self.crashes), 0)

    def test_resolver(self):
        self.coletar("_Zx")
        ident = next(iter(c.ler_indice(self.crashes)))
        self.assertEqual(c.resolver(ident, "era o mod B", self.crashes), 0)
        self.assertEqual(c.pendentes(self.crashes), 0)
        self.assertIn("era o mod B", (self.crashes / f"{ident}.md").read_text())
        self.assertEqual(c.resolver("nada", "x", self.crashes), 2)

    def falso(self, corpo):
        exe = self.jogo / "BaldursGateII"
        exe.write_text("#!/bin/sh\necho abri\n" + corpo + "\n")
        exe.chmod(0o755)
        with mock.patch.dict(os.environ, {"DISPLAY": ":0"}):
            return c.jogar(self.jogo, self.crashes, self.logs)

    def test_biblioteca_dos_convidados_so_com_o_1650(self):
        import convidados
        exe, menu = self.jogo / "BaldursGateII", self.jogo / "override" / "ui.menu"
        menu.parent.mkdir(exist_ok=True)
        with mock.patch.dict(os.environ, {"LD_PRELOAD": ""}):
            exe.write_bytes(b"\x7fELF" + b"GNU\0" + convidados.build_id())
            menu.write_text("name 'RIGHT_SIDEBAR'")
            self.assertNotIn("convidados.so", c.com_convidados(self.jogo)["LD_PRELOAD"])
            self.assertIn("biografia.so", c.com_convidados(self.jogo)["LD_PRELOAD"])  # P384: conserto do motor, nao depende de componente
            self.assertIn("quedas.so", c.com_convidados(self.jogo)["LD_PRELOAD"])  # P82: idem; queda 20270101-132442
            menu.write_text("name 'UV_CONVIDADOS'")
            self.assertIn("convidados.so", c.com_convidados(self.jogo)["LD_PRELOAD"])
            exe.write_bytes(b"\x7fELF" + b"GNU\0" + bytes(20))
            self.assertEqual(c.com_convidados(self.jogo)["LD_PRELOAD"], "")

    def test_biblioteca_da_virtude_so_com_o_2200(self):
        import virtude
        exe, marca = self.jogo / "BaldursGateII", self.jogo / "override" / virtude.MARCA
        marca.parent.mkdir(exist_ok=True)
        with mock.patch.dict(os.environ, {"LD_PRELOAD": ""}):
            exe.write_bytes(b"\x7fELF" + b"GNU\0" + virtude.convidados.build_id())
            self.assertNotIn("virtude.so", c.com_convidados(self.jogo)["LD_PRELOAD"])
            marca.write_text("2DA V1.0")
            self.assertIn("virtude.so", c.com_convidados(self.jogo)["LD_PRELOAD"])
            exe.write_bytes(b"\x7fELF" + b"GNU\0" + bytes(20))
            self.assertEqual(c.com_convidados(self.jogo)["LD_PRELOAD"], "", "executavel que ela nao conhece")

    def test_marca_em_maiuscula_tambem_liga(self):
        """como a instalacao de verdade grava: UVVIRTUD.2da e UVSURPR0.spl"""
        import pericias
        import virtude
        o = self.jogo / "override"
        o.mkdir(exist_ok=True)
        (self.jogo / "BaldursGateII").write_bytes(b"\x7fELF" + b"GNU\0" + virtude.convidados.build_id())
        for m in (virtude.MARCA, pericias.MARCA):
            (o / (m[:-4].upper() + m[-4:])).write_text("x")
        with mock.patch.dict(os.environ, {"LD_PRELOAD": ""}):
            liga = c.com_convidados(self.jogo)["LD_PRELOAD"]
        self.assertIn("virtude.so", liga)
        self.assertIn("pericias.so", liga)

    def test_jogar_normal_nao_gera_nada(self):
        self.assertEqual(self.falso("exit 0"), 0)
        self.assertEqual(c.ler_indice(self.crashes), {})

    def test_jogar_codigo_de_erro_e_morto_a_forca(self):
        self.assertEqual(self.falso("exit 3"), 1)
        self.assertEqual(self.falso("kill -9 $$"), 1)
        textos = "".join(f.read_text() for f in self.crashes.glob("*.md"))
        for x in ("codigo 3", "travou?", "abri"):
            self.assertIn(x, textos)

    def test_sem_tela_nem_abre(self):
        (self.jogo / "BaldursGateII").write_text("")
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(c.jogar(self.jogo, self.crashes, self.logs), 2)

    def test_instalar_grava_a_fonte_e_desinstalar_apaga_as_duas(self):
        base = self.crashes.parent / "instalar"
        base.mkdir()
        fontes, unidades = base / "fontes", base / "unidades"
        fontes.mkdir()
        with mock.patch.multiple(c, FONTES=fontes, UNIDADES=unidades, ATALHO=base / "a.desktop"), \
                mock.patch.object(c, "rodar"), mock.patch.object(c.subprocess, "run", return_value=mock.Mock(returncode=0)):
            c.sistema(True, False)
            self.assertEqual(list(fontes.iterdir()), [])
            c.sistema(True, True)
            for n in ("eet-crash.service", "eet-crash.path"):
                self.assertEqual((fontes / n).read_text(), (unidades / n).read_text())
            self.assertFalse((fontes / "a.desktop").exists())
            c.sistema(False, True)
            self.assertEqual(list(fontes.iterdir()) + list(unidades.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
