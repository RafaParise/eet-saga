import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as F


class Testes(unittest.TestCase):
    def test_passos(self):
        self.assertEqual(F.ler_passo("espera:1.5"), ("espera", 1.5))
        self.assertEqual(F.ler_passo("clique:10,20"), ("clique", (10, 20)))
        self.assertEqual(F.ler_passo("texto:a:b"), ("texto", "a:b"))
        for ruim in ("espera", "foto:", "apagar:tudo"):
            with self.assertRaises(SystemExit):
                F.ler_passo(ruim)

    def test_roteiros_prontos_sao_validos(self):
        for nome, r in F.ROTEIROS.items():
            passos = [F.ler_passo(p) for p in r.split()]
            fotos = [v for t, v in passos if t == "foto"]
            self.assertEqual(len(fotos), len(set(fotos)), nome)
            self.assertTrue(all(0 <= v[0] < 1280 and 0 <= v[1] < 720 for t, v in passos if t == "clique" and not isinstance(v, str)), nome)
        for ruim in (["j", "d"], ["j", "d", "foto:a", "--roteiro", "interface"]):  # nem nada, nem os dois
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                F.main(ruim)

    def test_a_foto_espera_o_png_inteiro_e_troca_a_velha(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            falso = t / "gamescopectl"  # grava metade, demora e so depois termina, como o de verdade
            falso.write_text('#!/bin/sh\n(printf metade > "$2"; sleep 0.6; printf "metadeIEND1234" > "$2") &\n')
            falso.chmod(0o755)
            (t / "a.png").write_text("velhaIEND1234")
            subprocess.run(["sh", "-c", F.roteiro(["foto:a"], t)], env={**os.environ, "PATH": f"{t}:{os.environ['PATH']}"},
                           check=True, stdout=subprocess.DEVNULL)
            self.assertEqual((t / "a.png").read_text(), "metadeIEND1234")

    def test_combinacao_fica_apertada_e_console_vai_no_historico(self):
        self.assertIn("keydown ctrl; sleep 0.15; xdotool keydown space", F.roteiro(["tecla:ctrl+space"], Path("/x")))
        t = F.roteiro(["console:1", "console:2"], Path("/x"))
        self.assertIn("mousemove 1100 420", t)
        self.assertIn("mousemove 1100 468", t)  # o 1 ja usado empurrou o 2
        self.assertIn("'String1',[==[C:b('x')]==]", F.historico(["C:a()", "C:b('x')"])[1])

    def test_console_fora_das_dez_linhas_do_historico_recusa(self):
        F.roteiro([f"console:{k}" for k in range(8, 0, -1)], Path("/x"))  # ordem inversa: sempre a mesma linha
        with self.assertRaises(SystemExit):
            F.roteiro([f"console:{k}" for k in range(1, 8)], Path("/x"))

    def test_grava_insiste_com_escape_ate_o_save_nascer(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            save = t / F.PERFIL / "save" / "000000001-x"
            # o jogo de mentira esta nas Opcoes: so grava (no Return) depois de dois Escapes
            (t / "xdotool").write_text(f'#!/bin/sh\n[ "$*" = "key Escape" ] && echo e >>"{t}/esc"\n'
                                       f'[ "$*" = "key Return" ] && echo r >>"{t}/ret" && [ -f "{t}/esc" ] && [ $(wc -l <"{t}/esc") -ge 2 ] && mkdir -p "{save}" && : >"{save}/BALDUR.SAV"\nexit 0\n')
            (t / "sleep").write_text("#!/bin/sh\n")
            for x in ("xdotool", "sleep"):
                (t / x).chmod(0o755)
            subprocess.run(["bash", "-c", F.roteiro(["grava:6"], t)], env={**os.environ, "HOME": str(t), "PATH": f"{t}:{os.environ['PATH']}"}, check=True)
            self.assertTrue((save / "BALDUR.SAV").is_file())
            self.assertEqual((t / "ret").read_text().count("r"), 3)  # parou na hora em que gravou

    def test_copia_os_saves_da_partida(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / F.PERFIL / "save" / "1-x").mkdir(parents=True)
            (t / F.PERFIL / "save" / "1-x" / "BALDUR.gam").write_text("g")
            for _ in range(2):  # a segunda vez troca, nao aninha
                subprocess.run(["sh", "-c", F.roteiro(["saves:antes"], t / "d")], env={**os.environ, "HOME": str(t)},
                               check=(t / "d").mkdir(exist_ok=True) is None)
            self.assertEqual([p.name for p in (t / "d" / "antes").iterdir()], ["1-x"])

    def test_espera_o_log_e_para_se_nao_vier(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "jogo.log").write_text("INFO: CHAPTER,m_nValue=13\n")
            r = F.roteiro(["log:CHAPTER,m_nValue=13"], t)
            self.assertEqual(subprocess.run(["sh", "-c", r]).returncode, 0)
            r = F.roteiro(["log:NAO.VEM"], t).replace("seq 80", "seq 1").replace("kill -9 $J", "true")
            self.assertEqual(subprocess.run(["sh", "-c", r]).returncode, 3)
            self.assertIn("nao veio no log: NAO.VEM", (t / "jogo.log").read_text())

    def test_quando_para_guarda_a_tela_em_que_parou(self):
        for passo, prazo in (("log:NAO.VEM", "seq 80"), ("pula:NAO.VEM", "seq 100")):
            with self.subTest(passo), tempfile.TemporaryDirectory() as t:
                t = Path(t)
                (t / "jogo.log").write_text("INFO: CHAPTER,m_nValue=13\n")
                for nome, corpo in (("gamescopectl", 'printf "telaIEND1234" > "$2"'), ("xdotool", "true")):
                    (t / nome).write_text(f"#!/bin/sh\n{corpo}\n")
                    (t / nome).chmod(0o755)
                env = {**os.environ, "PATH": f"{t}:{os.environ['PATH']}"}
                subprocess.run(["sh", "-c", F.roteiro(["log:CHAPTER"], t)], env=env, check=True)
                self.assertFalse((t / "parou.png").exists())  # quem passa nao deixa foto
                r = F.roteiro([passo], t).replace(prazo, "seq 1").replace("sleep 3", "true").replace("kill -9 $J", "true")
                self.assertEqual(subprocess.run(["sh", "-c", r], env=env).returncode, 3)
                self.assertEqual((t / "parou.png").read_text(), "telaIEND1234")

    def test_jogo_que_caiu_nao_segura_a_prova(self):
        for escreveu, quer in (("", 5), ("UVREF.x\n", 0)):
            with self.subTest(quer), tempfile.TemporaryDirectory() as t:
                (Path(t) / "jogo.log").write_text(escreveu)
                r = subprocess.run(["sh", "-c", "true & J=$!\nsleep 0.2\n" + F.roteiro(["log:UVREF.x", "log:UVREF.x"], Path(t))], timeout=10)
                self.assertEqual(r.returncode, quer)
                self.assertEqual("o jogo morreu" in (Path(t) / "jogo.log").read_text(), quer == 5)


if __name__ == "__main__":
    unittest.main()


def test_botao_pelo_menu_do_jogo(tmp_path):
    import pytest
    ui = "menu\n{\n\tname 'LOAD'\n\tlabel\n\t{\n\t\tarea 0 0 1024 768\n\t}\n\tbutton\n\t{\n\t\tarea 803 114 149 32\n\t\ttext lua \"getUiString(x and 'LOAD_BUTTON' or 'IMPORT_BUTTON')\"\n\t}\n" \
         "\tbutton\n\t{\n\t\tarea 803 166 149 32\n\t\ttext \"DELETE_BUTTON\"\n\t}\n}\nmenu\n{\n\tname 'SAVE'\n\tlabel\n\t{\n\t\tarea 0 0 10 10\n\t\ttext \"SO_NO_SAVE\"\n\t}\n}\n"
    assert F.botao(ui, "LOAD/LOAD_BUTTON") == (983, 122)
    assert F.botao(ui, "LOAD/DELETE_BUTTON") == (983, 171)
    for ruim in ("LOAD/SO_NO_SAVE", "NADA/LOAD_BUTTON", "LOAD"):
        with pytest.raises(SystemExit):
            F.botao(ui, ruim)
    (tmp_path / "override").mkdir()
    (tmp_path / "override/UI.MENU").write_text(ui)
    assert F.mirar(["espera:2", "clique:LOAD/LOAD_BUTTON", "clique:3,4"], tmp_path) == ["espera:2", "clique:983,122", "clique:3,4"]
    with pytest.raises(SystemExit):
        F.roteiro(["clique:LOAD/LOAD_BUTTON"], tmp_path)


FOLHA = "\tlabel\n\t{\n\t\tarea 0 0 1024 768\n\t}\n"


def _botao(y, texto, x=700):
    return f"\tbutton\n\t{{\n\t\tarea {x} {y} 100 40\n\t\ttext \"{texto}\"\n\t}}\n"


def test_heroi_nas_duas_interfaces():
    import cliques_fixos as c
    import pytest
    velha = c.menus("menu\n{\n\tname 'CHARACTER_SELECT'\n" + FOLHA + "".join(_botao(y, "IMPORT_BUTTON") for y in (100, 300, 500)) + "}\n")
    nova = c.menus("menu\n{\n\tname 'CHARACTER_SELECT'\n" + FOLHA + _botao(700, "IMPORT_BUTTON") + "}\n")
    assert F.escolhe(velha, "heroi", 2) == ["clique:CHARACTER_SELECT/IMPORT_BUTTON#2"]
    assert F.escolhe(nova, "heroi", 4)[0] == "clique:640,536" and F.escolhe(nova, "equipe", 1)[0] == "clique:640,156"
    with pytest.raises(SystemExit):
        F.escolhe(velha, "equipe", 1)


def test_achar_pelo_lugar_do_inventario_pela_dica_e_menu_menor():
    import cliques_fixos as c
    ms = c.menus("menu\n{\n\tname 'INVENTORY'\n" + FOLHA + "\tslot { name \"s\" area 100 200 46 46 bam X slotinfo \"characters[id].equipment.weapon1\" }\n}\n"
                 "menu\n{\n\tname 'BARRA'\n\talign right top\n\tbutton\n\t{\n\t\tarea 10 20 150 32\n\t\ttooltip lua \"getTooltipWithHotkey(1,16306)\"\n\t\taction\n\t\t\"\n\t\t\tabre(2)\n\t\t\"\n\t}\n}\n")
    assert c.achar(ms, "INVENTORY/weapon1") == (275, 209)
    assert c.achar(ms, "NAO/x|BARRA/16306") == c.achar(ms, "BARRA/abre") == (1210, 34)  # encostado a direita: a largura e a dos elementos
    assert c.achar(ms, "BARRA/1630") is None


def test_chama_usa_sempre_o_topo_e_sobe_com_a_interface():
    r = F.roteiro(["chama:1", "chama:1"], Path("/x"), 200)
    assert r.count("mousemove 1100 220") == 2 and "mousemove 1100 420" not in r
    assert F.roteiro(["chama:aberto"], Path("/x")).count("keydown space") == 1


def test_campanha_pelo_nome_numa_tabela_so():
    """25/12/2026: o roteiro black-pits clicava em 427,352, que virou o Icewind Dale quando a lista cresceu"""
    import provar_campanhas as c
    assert {n: x[0] for n, x in c.CAMPANHAS.items()} == F.ALTURA
    assert len(set(F.ALTURA.values())) == len(F.ALTURA)
    r = F.ROTEIROS["black-pits"]
    assert r.index(F.campanha("bp1")) < r.index("foto:bp-menu") < r.index(F.campanha("bg1")) < r.index("foto:bg1-importar")
    assert f"clique:427,{F.ALTURA['iwd1']} " not in r


def test_console_sobe_com_qualquer_grafia_do_arquivo(tmp_path):
    import foto_jogo
    (tmp_path / "override").mkdir()
    assert foto_jogo.sobe_console(tmp_path) == 0
    (tmp_path / "override/UI2BAIXO.mos").touch()
    assert foto_jogo.sobe_console(tmp_path) == 200
