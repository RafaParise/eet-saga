"""Icewind Dale 2: a vitoria leva ao navio, o bau e uma regiao com desenho, a narracao pede a volta, e o homem do cais tem o texto aprovado"""
import re
import struct
from pathlib import Path

import pytest
from instalar import AQUI, weidu
from test_luth1281 import FALAS, arq

JOGO = Path.home() / "Jogos/_teste-limpo"
D = re.sub(r"(?m)^//.*", "", (AQUI / "dlg/uvcais.d").read_text(encoding="utf-8"))
TRA = {int(n): t for n, t in re.findall(r"@(\d+) = ~([^~]*)~", (AQUI / "tra/cais.tra").read_text(encoding="utf-8"))}


@pytest.mark.skipif(not FALAS.exists(), reason="precisa do texto aprovado")
def test_o_texto_e_o_aprovado():
    junto = lambda x: " ".join(re.sub(r"[>*]", " ", x).split())  # noqa: E731
    tudo = junto(FALAS.read_text(encoding="utf-8"))
    assert len(TRA) == 6 and all(junto(t) in tudo for t in TRA.values())


def test_uma_pagina_e_a_volta_so_pela_narracao():
    assert D.count("JOURNAL @504") == 1 == D.count("JOURNAL @505") and D.count('SetGlobal("UVLUTHF2","GLOBAL",1)') == 1
    narra = D[D.index("uvnarra"):]
    assert narra.count("DestroySelf()") == 2 == narra.count("REPLY") and "@230" in narra


def test_dois_cliques_no_bau_nao_repetem_a_narracao():
    tph = (AQUI / "lib/cais.tph").read_text(encoding="utf-8")
    cria, clique = tph.split("<<<<<<<< .../uv_bau.baf")[1].split(">>>>>>>>")[0].split("\nEND")[:2]
    com, sem = tph.split("OUTER_TEXT_SPRINT uv_abre ~%uv_abre%")[1].split("\nEND")[:2]
    assert "Clicked(" in clique and "StartStore" not in clique and "Clicked(" not in com + sem  # o clique so pede; abre quem espera a anotacao (guardado.tph)
    assert all('!Exists("uvnarra")' in b.split("THEN")[0] for b in (clique, com)) and 'SetGlobal("UVNARRAC","GLOBAL",1)' in com
    assert 'Global("UVNARRAC","GLOBAL",1)' in cria.split("THEN")[0] and 'SetGlobal("UVNARRAC","GLOBAL",0)' in cria and "\n    CreateCreature(\"uvnarra\"" in cria
    assert "uvnarra" not in sem and all('StartStore("uvbau2"' in b and b.index("StartStore") < b.index("SmallWait") < b.index('"UVGUARDA2","GLOBAL",4') for b in (com, sem))
    assert '!Global("IWDEET_IWD2_COMPLETE","GLOBAL",1)' in sem


def test_ninguem_da_equipe_cria_criatura():
    """morto e fora de area, quem cria criatura derruba o jogo (SIGSEGV em GetNearestOpenSquare, 29/12, 00:57): cria a regiao ou a area"""
    for f in [*(AQUI / "lib").glob("*.tph"), *(AQUI / "lib").glob("*.baf"), *(AQUI / "dlg").glob("*.d")]:
        t = re.sub(r"(?m)//.*", "", f.read_text(encoding="utf-8"))
        assert not re.search(r"ActionOverride\((Player\d|\"[^\"]*\"|[^,]*),\s*CreateCreature", t), f.name


def texto(t, n):
    weidu(t, "--out", "univo_vidente", f"{n}.bcs")
    return next(p for p in (t / "univo_vidente").iterdir() if p.name.lower() == f"{n}.baf").read_text()


def blocos(t):
    return [" ".join(re.sub(r"//.*", "", b).split()) for b in re.split(r"(?m)^END\s*$", t) if b.strip()]


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_com_o_protagonista_morto(uma_vez):
    """morto, ele fica sem area: ninguem abre conversa nem bau com ele (SIGSEGV em StartDialog, 29/12, 01:55), e o conduto o levanta antes de tomar qualquer coisa"""
    for n in ("uvnarra", "uvnarm", "uvbau"):
        bs = [b for b in blocos(texto(uma_vez, n)) if "StartDialogNoSet(" in b or "StartStore(" in b]
        assert len(bs) == (12 if n == "uvbau" else 6), n
        for b in bs:
            k = re.search(r"(?:StartDialogNoSet\(|\"uvbau2\",)Player(\d)", b)[1]
            antes = b.split("THEN")[0]
            assert f"InMyArea(Player{k})" in antes and f"!StateCheck(Player{k},STATE_REALLY_DEAD)" in antes, (n, b)
    assert "Player1" not in re.sub("//.*", "", (AQUI / "lib/uvluth1.baf").read_text(encoding="utf-8"))
    for area, pede in (("id1006", "UVLUTHF"), ("iw1000", "UVLUTHF2")):
        bs = blocos(texto(uma_vez, area))
        ergue = [i for i, b in enumerate(bs) if '"bdresurr",Player1' in b]
        usa = [i for i, b in enumerate(bs) if f'Global("{pede}","GLOBAL",1)' in b and i not in ergue]
        assert len(ergue) == 5 and max(ergue) < min(usa), area
        assert all(f'Global("{pede}","GLOBAL",1)' in bs[i] and " StateCheck(Player1,STATE_REALLY_DEAD)" in bs[i] and "Continue()" not in bs[i] for i in ergue), area


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_instalado(uma_vez, duas_vezes):
    fim, cais, cidade = (texto(uma_vez, n) for n in ("iw6300", "iw1000", "iw1100"))
    assert texto(uma_vez, "uvto1000").count("EndCutSceneMode()") == 1 == texto(duas_vezes, "uvto1000").count("EndCutSceneMode()") and "SetCutSceneLite" not in texto(uma_vez, "uvto1000") and "SetCutSceneLite(TRUE)" in texto(uma_vez, "iwto1000")
    assert 'StartCutSceneEx("uvto1000",FALSE)' in fim and "iwtoEET" not in fim and fim.count("StartMovie") == 1
    assert cais.count('StartCutSceneEx("iwtoEET",FALSE)') == 1 and cais.count('CreateCreature("uvluth2"') == 1 and 'GiveItemCreate("uvlivr7"' in cais
    assert cais.count('IncrementGlobal("UVOURO2"') == 18 and 'ActionOverride("UVTOMADO2",TakeCreatureItems(Player6,ALL))' in cais and "@" not in cais.replace("//", "")
    assert cidade.count('SetGlobal("UVLUTHS","GLOBAL",1)') == 1
    a = arq(uma_vez, "iw1000.are")
    assert a == arq(duas_vezes, "iw1000.are") and all(arq(uma_vez, f"{n}.bcs") == arq(duas_vezes, f"{n}.bcs") for n in ("iw1000", "iw1100", "iw6300"))
    nome = lambda o, tam, n: [a[o + tam * i:o + tam * i + 32].split(b"\0")[0] for i in range(n)]  # noqa: E731
    o, n = struct.unpack_from("<I", a, 0x5C)[0], struct.unpack_from("<H", a, 0x5A)[0]
    i = nome(o, 0xC4, n).index(b"UVBAU")
    r = a[o + 0xC4 * i:o + 0xC4 * (i + 1)]
    assert struct.unpack_from("<H", r, 0x20)[0] == 1 and struct.unpack_from("<4H", r, 0x22) == (2540, 905, 2590, 945) and r[0x7C:0x84].rstrip(b"\0").lower() == b"uvbau" and struct.unpack_from("<H", r, 0x2A)[0] == 4
    assert b"gcrate01" in a.lower() and arq(uma_vez, "uvbau.bcs") and arq(uma_vez, "uvnarra.dlg") and arq(uma_vez, "uvluth2.dlg")
    sem, com = arq(uma_vez, "uvnarra.cre")[8:16], arq(uma_vez, "uvluth1.cre")[8:16]
    assert arq(uma_vez, "uvluth2.cre")[8:16] == sem != com  # narracao sem dono: o homem do cais nao se anuncia
