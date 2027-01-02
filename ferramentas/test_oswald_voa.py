"""P411: o 2910 com WeiDU de verdade numa pasta pequena: a fala, os voos, a loja, o texto aprovado, e nada do que havia muda."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import oswald_voa as o
from mini_weidu import MOD, instalar
from test_gerar_arremesso import COPIA

pytestmark = pytest.mark.skipif(not (COPIA / "chitin.key").exists() or not shutil.which("weidu"), reason="sem a copia ou o weidu")
TRA = (MOD / "tra/pt_br/setup.tra").read_text(encoding="utf-8")
FALAS = "\n".join(re.findall(r"(?ms)^@17(?:0[5-9]|1[0-6]) = ~.*?~$", TRA))


@pytest.fixture(scope="module")
def posto(tmp_path_factory):
    t = tmp_path_factory.mktemp("osw") / "j"
    l = instalar(t, "oswald_voa.tph", [("11oswald", "dlg")], ("ids",), falas=FALAS)
    return t, l


def dlg(t):
    return next(p for p in (t / "override").iterdir() if p.name.lower() == "11oswald.dlg").read_bytes()


def test_o_jogo_de_antes_reprova_e_o_instalado_passa(posto):
    t, l = posto
    assert o.defeitos(l.ler("11oswald", "dlg")) != []
    assert o.defeitos(dlg(t)) == []


def test_nenhuma_fala_original_muda(posto):
    t, l = posto
    antes, depois = o.ler(l.ler("11oswald", "dlg")), o.ler(dlg(t))
    assert [x[1:] for x in depois[:len(antes)]] == [x[1:] for x in antes]
    ordem = lambda fs: [i for _, i in sorted((g, i) for i, (g, _, _) in enumerate(fs[:len(antes)]) if g is not None)]
    assert ordem(depois) == ordem(antes)
    for area in (*o.VOOS, *o.FORA):
        for acordado in (0, 1, 2):
            v = dict(o.HISTORIA, **{"40OswaldAwake": acordado})
            assert o.entra(depois, area, v) == o.entra(antes, area, v)


def test_o_texto_e_o_que_o_rafael_aprovou():
    f = (MOD.parent.parent / "docs/FALA-OSWALD.md").read_text(encoding="utf-8").split("<!-- so para nos -->")[0]
    certo = [x.strip() for x in re.findall(r"(?m)^(?:\*\*[^*]+:\*\*|[1-4]\.) (.+)$", f)]
    posto = re.findall(r"(?ms)^@17(?:0[6-9]|1[0-6]) = ~(.*?)~$", FALAS)
    assert len(certo) == 11 and sorted(certo) == sorted(posto)


def test_as_cenas_compilam_e_a_de_ida_chama_a_de_chegada(posto):
    t, _ = posto
    ov = {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir() if p.suffix.lower() == ".bcs"}
    assert b'"uvoswt2"' in ov["uvoswt1.bcs"] and ov["uvoswt2.bcs"].count(b"IW1100") == 7


def test_instalar_por_cima_da_no_mesmo(posto, tmp_path):
    t, _ = posto
    instalar(tmp_path / "j", "oswald_voa.tph", (), ("ids",), falas=FALAS, prontos={"11oswald.dlg": dlg(t)})
    assert dlg(tmp_path / "j") == dlg(t)


@pytest.mark.parametrize("velho,novo,diz", [
    (b'"IWDEET_IWD2_COMPLETE","GLOBAL",1', b'"IWDEET_IWD2_COMPLETE","GLOBAL",0', "antes da vitoria"),
    (b'StartCutSceneEx("O_4001a",FALSE)', b'StartCutSceneEx("O_4001x",FALSE)', "voos errados"),
    (b'!Global("Oswald_Has_No_Pants","GLOBAL",1)', b'!Global("Oswald_Has_No_Pants","GLOBAL",0)', "conversa antiga"),
    (b'!AreaCheck("IW6000")', b'!AreaCheck("IW6666")', "voos errados"),
])
def test_o_conferidor_ve_o_estrago(posto, velho, novo, diz):
    d = dlg(posto[0])
    assert velho in d
    assert any(diz in x for x in o.defeitos(d.replace(velho, novo)))
