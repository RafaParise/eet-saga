"""O velho Luth: texto aprovado palavra por palavra, toda conversa tem saida, e as variaveis de que a saga depende continuam as mesmas"""
import re
from pathlib import Path

import pytest
from instalar import AQUI, weidu
from test_luth1281 import FALAS, arq

D = re.sub(r"(?m)^//.*|//(?= ).*", "", (AQUI / "dlg/fciwdelm.d").read_text(encoding="utf-8"))
TRA = {int(n): t for n, t in re.findall(r"@(\d+) = ~([^~]*)~", (AQUI / "tra/luth.tra").read_text(encoding="utf-8"))}
ESTADOS = {m[1]: m[2] for m in re.finditer(r"BEGIN (\w+) (SAY.*?)\bEND\b", D, re.S)}
JOGO = Path.home() / "Jogos/_teste-limpo"


@pytest.mark.skipif(not FALAS.exists(), reason="precisa do texto aprovado")
def test_o_texto_e_o_aprovado():
    junto = lambda x: " ".join(re.sub(r"[>*]", " ", x).split())  # noqa: E731
    tudo = junto(FALAS.read_text(encoding="utf-8"))
    assert not [n for n, t in TRA.items() if junto(t) not in tudo]
    assert set(TRA) == {int(n) for n in re.findall(r"@(\d+)", D)}


def test_toda_conversa_tem_saida():
    vai = {n: set(re.findall(r"GOTO (\w+)", b)) for n, b in ESTADOS.items()}
    assert set().union(*vai.values()) <= set(ESTADOS)
    sai = {n for n, b in ESTADOS.items() if "EXIT" in b}
    for _ in ESTADOS:
        sai |= {n for n in ESTADOS if vai[n] & sai}
    assert sai == set(ESTADOS)


def poe(var, valor):
    return [n for n, b in ESTADOS.items() if f'SetGlobal("{var}","GLOBAL",{valor})' in b]


def test_os_numeros_de_que_a_saga_depende():
    F = "FC_GLOBAL_IWD_VARIABLE"
    assert poe(F, 4) == ["ida1_aceita"] == poe("UVTEMPO", 1) and poe(F, 10) == ["ida2_bau"] == poe("UVTEMPO", 2) and poe(F, 6) == ["volta1_fim"] and poe(F, 12) == ["volta2_fim"]
    assert 'StartCutSceneEx("IDSHCUT1",TRUE)' in ESTADOS["ida1_aceita"] and 'StartCutSceneEx("IWSHCUT1",TRUE)' in ESTADOS["ida2_bau"]
    for n, premio in (("volta1_fim", ("BLOOD", "24000", "10000", "uvbau1")), ("volta2_fim", ("Z6SWDCSS", "120000", "10000", "uvbau2"))):
        assert all(p in ESTADOS[n] for p in premio)
    assert "DestroySelf" not in D
    # uma pagina so por caso, e o fecho sempre com uma
    for n, k in (("volta1_hjollder", 3), ("volta2", 2)):
        assert ESTADOS[n].count("JOURNAL") == k == ESTADOS[n].count("GOTO")


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_instalado(uma_vez):
    assert arq(uma_vez, "fciwdelm.dlg")
    weidu(uma_vez, "--out", "univo_vidente", "fciwdelm.bcs")
    r = next(p for p in (uma_vez / "univo_vidente").iterdir() if p.name.lower() == "fciwdelm.baf").read_text()
    da = set(re.findall(r'GlobalGT\("UVB1(\w[^"]*)","GLOBAL",0\)', r))
    assert len(da) > 100 and r.count('GiveGoldForce(') == 36 and r.count('SetGlobal("UVLUTHR","GLOBAL",0)') == 1 and {n for n in re.findall(r'GlobalGT\("UVB2(\w[^"]*)","GLOBAL",0\)', r)} == da
    assert all(f'GiveItemCreate("{n}",Player1,1,0,0)' in r for n in da) and "StartDialogNoSet(LastSeenBy(Myself))" in r
