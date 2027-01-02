"""test_cores_da_fala.py - componente 2240 com o WeiDU de verdade e TODAS as conversas do jogo, numa pasta temporaria: a cor bate com a acao, palavra nenhuma muda, rodar de novo nao muda nada"""
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cores_da_fala as c  # noqa: E402
import virtude as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402
from test_moradores_do_vale import brinquedo, instalar  # noqa: E402

LIB = v.ATOS.parent


def tlk(p):
    b = p.read_bytes()
    n, o = struct.unpack_from("<II", b, 10)
    def txt(i):
        if not 0 <= i < n:
            return ""
        de, q = struct.unpack_from("<II", b, 18 + 26 * i + 18)
        return b[o + de:o + de + q].decode("utf-8")
    return txt


@pytest.fixture(scope="module")
def pronto(tmp_path_factory):
    t, l = tmp_path_factory.mktemp("cores"), Leitor(COPIA)
    antes = {f"{n.lower()}.dlg": l.ler(n, "dlg") for n in l.nomes("dlg")}
    antes |= {f"{n}.bcs": l.ler(n, "bcs") for n in ("baldur", "baldur25", "bdbaldur")} | {"ui.menu": l.ler("ui", "menu")}
    brinquedo(t, [LIB / "virtude.tph", LIB / "virtude_troca.lua", LIB / "cores_da_fala.tph"], antes.items(), [(f"{n}.ids", l.ler(n, "ids")) for n in l.nomes("ids")] + [("xplevel.2da", l.ler("xplevel", "2da"))])  # o virtude.tph le a tabela desde o P401
    shutil.copy(v.ATOS, t / "m/lib")
    shutil.copy(LIB / "cores_da_fala.lua", t / "m/lib")
    return t, antes, *instalar(t, 0, 1, prazo=600)  # todas as conversas do jogo: com uma leva montando ao lado passa dos 100 s


def conversas(d):
    return c.grafo({n[:-4]: b for n, b in d.items() if n.endswith(".dlg")})


def test_cor_bate_e_palavra_nao_muda(pronto):
    t, antes, um, dois = pronto
    assert {n for n in um if um[n] != dois[n]} == set(), "rodar de novo mudou"
    g, novo, velho = conversas(um), tlk(t / "lang/pt_BR/dialog.tlk"), tlk(COPIA / "lang/pt_BR/dialog.tlk")
    dif, n = c.comparar(g, novo)
    print(n)
    assert not dif, dif[:8]
    assert n[1] > 150 and n[-1] > 250 and n[0] > 700 and not n["outra"]
    g0 = conversas(antes)
    assert g0.keys() == g.keys() and not c.palavras(g, novo, g0, velho)
    assert all([(x[0], x[3]) for x in g0[k][2]] == [(x[0], x[3]) for x in g[k][2]] for k in g0)


def test_interface(pronto):
    """a funcao de verdade: ligada deixa a cor, desligada ou escolhida tira; o ui.menu so ganha a chamada e a opcao"""
    _, antes, um, _ = pronto
    a, d = antes["ui.menu"].decode("latin1"), um["ui.menu"].decode("latin1")
    assert d.count("uvCorDaFala(") == 1 and d.count("'Cores da Fala'") == 1
    volta = re.sub(r"\n\t\{'(?:Cores nas Respostas|Alinhamento Pelos Atos|Queda do Paladino e do (?:Patrulheiro|Mateiro))'[^\n]*", "", d).replace("uvCorDaFala(worldPlayerDialogChoices[row].text, row == worldPlayerDialogSelection)", "worldPlayerDialogChoices[row].text")
    assert volta == a
    lua = shutil.which("lua") or shutil.which("luajit") or shutil.which("lua5.4")
    if not lua:
        pytest.skip("sem lua neste computador")
    prog = um["m_uvcor.lua"].decode() + """
local v = 1
function Infinity_GetINIValue() return v end
worldNPCDialogText = 'a'
local t = '^0xff212eff1. ^0xff60d860Sim.^-^-'
print(uvCorDaFala(t, false)) print(uvCorDaFala(t, true)) v = 0 print(uvCorDaFala(t, false)) worldNPCDialogText = 'b' print(uvCorDaFala(t, false))"""
    r = subprocess.run([lua, "-"], input=prog, capture_output=True, text=True, timeout=10)
    cheio, limpo = "^0xff212eff1. ^0xff60d860Sim.^-^-", "^0xff212eff1. Sim.^-"
    assert r.stdout.split("\n")[:4] == [cheio, limpo, cheio, limpo], r.stderr
