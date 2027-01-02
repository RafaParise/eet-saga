import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest
import prova_rapida as p
import provar_reforma as r

MENU = "".join(f"menu\n{{\n{nome}\n\tlabel\n\t{{\n\t\tarea 1 2 3 4\n\t\ttext lua \"uvAparNome()\"\n\t}}\n}}\n" for nome in p.GANCHOS)


def test_limpo_tira_so_o_gancho_mesmo_posto_duas_vezes():
    uma = r.gancho(MENU, p.GANCHOS)
    assert uma != MENU and p.limpo(uma) == MENU == p.limpo(r.gancho(uma, p.GANCHOS)) == p.limpo(MENU)


def test_limpo_tira_a_conversa_da_prova_e_deixa_o_rotulo_do_mod():
    """25/12: uma prova morta deixou o uvFala() na copia; a prova seguinte daria erro de Lua em toda conversa"""
    menu = r.gancho(MENU + "menu\n{\n\tname 'WORLD_DIALOG_CONFIRM'\n\tlabel\n\t{\n\t}\n}\n", {"name 'WORLD_DIALOG_CONFIRM'": "uvAparTick()"})
    assert p.limpo(r.gancho(menu, {"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"})) == menu


def test_segunda_prova_espera_a_primeira(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    ordem, avisos = [], []

    def segunda():
        with p.tranca(Path("_prova-x"), lambda *a, **k: avisos.append(a)):
            ordem.append("segunda")
    with p.tranca(Path("_prova-x")):
        t = threading.Thread(target=segunda)
        t.start()
        t.join(0.3)
        ordem.append("primeira")
    t.join(5)
    assert ordem == ["primeira", "segunda"] and avisos


def test_nenhuma_prova_le_variavel_pelo_getglobal_que_nao_devolve_nada():
    aqui = Path(p.__file__).parent
    assert [f.name for f in aqui.glob("*.py") if f.name != Path(__file__).name and re.search(r"[Cc]:GetGlobal\(", f.read_text(encoding="utf-8"))] == []


def test_tela_de_capitulo_aperta_pronto_uma_vez_e_variavel_ausente_vale_zero(tmp_path):
    luajit = shutil.which("luajit")
    if not luajit:
        pytest.skip("sem luajit")
    (tmp_path / "t.lua").write_text("""
agora, cliques, vars = 1000, 0, {UVX = 7}
function Infinity_GetClockTicks() return agora end
function Infinity_Log() end
function uvLog() end
function Infinity_GetScriptVarInt(n) return vars[n] end
chapterScreen = {IsDoneButtonClickable = function() return true end, OnDoneButtonClick = function() cliques = cliques + 1 end}
""" + p.CARGA + """
assert(uvLe('UVX') == 7 and uvLe('NADA') == 0)
uvCapitulo() assert(cliques == 0)
agora = 4500 uvCapitulo() uvCapitulo() assert(cliques == 1)
agora = 60000 uvCapitulo() assert(cliques == 1)
agora = 63500 uvCapitulo() assert(cliques == 2)
""")
    subprocess.run([luajit, tmp_path / "t.lua"], check=True)


def test_limpo_tira_tambem_o_gancho_da_tela_de_capitulo():
    menu = "menu\n{\n\tname 'CHAPTER'\n\tlabel\n\t{\n\t}\n}\nmenu\n{\n\tname 'EPILOGUE'\n\tlabel\n\t{\n\t}\n}\n"
    assert p.limpo(p.r.gancho(menu, p.CAPITULO)) == menu


def test_prazo_estourado_nao_deixa_jogo_orfao(tmp_path):
    """26/12: o prazo matava o foto_jogo.py com SIGKILL, o finally dele nao rodava e o jogo ficou 20 min aberto, segurando memoria e vaga"""
    filho = tmp_path / "filho.py"
    filho.write_text("import os, signal, subprocess, sys, time\n"
                     "signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))\n"
                     "n = subprocess.Popen(['sleep', '60'], start_new_session=True)\n"
                     f"open({str(tmp_path / 'neto')!r}, 'w').write(str(n.pid))\n"
                     "try:\n    time.sleep(60)\nfinally:\n    os.killpg(n.pid, signal.SIGKILL)\n    n.wait()\n")
    assert p.com_prazo([sys.executable, str(filho)], 1.5) is False
    assert not Path("/proc", (tmp_path / "neto").read_text()).exists()
    assert p.com_prazo([sys.executable, "-c", "pass"], 20) is True


def test_nenhuma_prova_abre_o_jogo_com_o_prazo_que_deixa_orfao():
    """quem chama o foto_jogo.py passa por prova_rapida.jogar; o timeout= do subprocess.run mata sem fechar o jogo"""
    ruins = [a.name for a in sorted(Path(p.__file__).parent.glob("provar_*.py"))
             for x in a.read_text(encoding="utf-8").split("subprocess.run(")[1:] if "f.__file__" in x[:300] and "timeout=" in x[:600]]
    assert not ruins


def test_jogar_devolve_a_saida_e_avisa_o_prazo():
    assert p.jogar([sys.executable, "-c", "raise SystemExit(3)"], 20) == 3
    with pytest.raises(p.subprocess.TimeoutExpired):
        p.jogar(["sleep", "30"], .3)


def test_segundo_sigterm_nao_corta_a_devolucao_do_menu(tmp_path):
    menu = tmp_path / "ui.menu"
    menu.write_text("com gancho")
    cod = f"""import signal, sys, time
sys.path.insert(0, {str(Path(p.__file__).parent)!r})
import prova_rapida as p
from pathlib import Path
signal.signal(signal.SIGTERM, p.uma_saida)
try:
    print("pronto", flush=True)
    time.sleep(20)
finally:
    print("limpando", flush=True)
    time.sleep(.6)
    p.troca(Path({str(menu)!r}), b"limpo")
"""
    q = p.subprocess.Popen([sys.executable, "-c", cod], stdout=p.subprocess.PIPE, text=True)
    for fala in ("pronto", "limpando"):
        assert q.stdout.readline().strip() == fala
        q.terminate()
    assert q.wait(20) == 143 and menu.read_text() == "limpo" and [x.name for x in tmp_path.iterdir()] == ["ui.menu"]


def test_toda_prova_cala_o_vigia_de_candlekeep(tmp_path, monkeypatch):
    """30/12 e 01/01/2027: um vigia andou ate os alvos e bateu neles; o dano passou por dano da flecha (P310), da adaga e do machado (P308). Vale para 100% das provas, sem lista"""
    copia, vistos = tmp_path / "_prova-x", []
    (copia / "override").mkdir(parents=True)
    (copia / "override/SEEENEMY.bcs").write_bytes(b"o do jogo")
    monkeypatch.setattr(p, "guardada", lambda c: tmp_path / "guarda")
    monkeypatch.setattr(p, "_rodar", lambda *a, **k: vistos.append({x.name.lower(): x.read_bytes() for x in (copia / "override").iterdir()}) or {})
    for postos in (None, {copia / "override/a.cre": b"alvo"}, lambda: {copia / "override/a.cre": b"alvo"}):
        p.rodar(copia, tmp_path / "d", {}, {}, postos=postos)
    assert all(v["seeenemy.bcs"] == b"SC\nSC\n" for v in vistos) and [v.get("a.cre") for v in vistos] == [None, b"alvo", b"alvo"]
    assert {x.name: x.read_bytes() for x in (copia / "override").iterdir()} == {"SEEENEMY.bcs": b"o do jogo"}



def test_mundo_congelado_avisa_e_partida_que_anda_nao():
    """02/01/2027: quatro rodadas da bebida foram lidas como defeito do mod, e o heroi estava morto"""
    r, f = "INFO: sAchieveID=NONE,m_sGlobalName=UVQGIRO,m_nValue=1", "INFO: LUA: UVREF fase 3."
    assert p.congelou("\n".join([f, r] * 4 + [f] * 12)) == (12, 16)
    assert p.congelou("\n".join([f, r] * 20)) is None
    assert p.congelou("\n".join([f, r] * 20 + [f] * 12)) is None  # tela aberta de proposito no fim
    assert p.congelou("\n".join([f] * 30)) is None  # copia sem o relogio
    assert p.congelou("") is None
