"""Hjollder depois da vitoria: texto aprovado, conversa original intacta sem a vitoria, e todo caminho novo leva a algum lugar"""
import re
import struct
from pathlib import Path

import pytest
from instalar import AQUI
from test_luth1281 import arq

JOGO = Path.home() / "Jogos/_teste-limpo"
VITORIA = 'Global("IWDEET_IWD1_COMPLETE","GLOBAL",1)'


def test_o_texto_e_o_aprovado():
    junto = lambda x: " ".join(re.sub(r"[>*]", " ", x).split())  # noqa: E731
    tudo = junto((AQUI.parent / "VOLTA-PELO-LUTH.md").read_text(encoding="utf-8").split("## Falas novas do Hjollder")[1].split("\n## ")[0])
    falas = re.findall(r"@(\d+) = ~([^~]*)~", (AQUI / "tra/hjollder.tra").read_text(encoding="utf-8"))
    assert len(falas) == 10 and all(junto(t) in tudo for n, t in falas if int(n) < 267)
    espera = junto((AQUI.parent / "VOLTA-PELO-LUTH.md").read_text(encoding="utf-8").split("## Falas de 27/12/2026, 00h55")[1].split("\n## ")[0])
    assert "APROVADAS" in espera and all(junto(t) in espera for n, t in falas if int(n) >= 267)


def ler(d):
    """[(gatilho, texto, [(marcas, texto, gatilho, acao, destino)])] de um .dlg"""
    ns, os_, _nt, ot, ost, _a, ott, _b, oa, _c = struct.unpack_from("<10I", d, 8)
    s = lambda o, i: " ".join(d[(p := struct.unpack_from("<II", d, o + 8 * i))[0]:p[0] + p[1]].decode("latin1").split())  # noqa: E731
    out = []
    for q in range(ns):
        t, f, n, tr = struct.unpack_from("<4I", d, os_ + 16 * q)
        r = []
        for j in range(f, f + n):
            fl, tx, _j, tg, ac, rf, nx = struct.unpack_from("<5I8sI", d, ot + 32 * j)
            r.append((fl & ~0x40, tx if fl & 1 else None, s(ott, tg) if fl & 2 else "", s(oa, ac) if fl & 4 else "", None if fl & 8 else (rf.split(b"\0")[0].decode().lower(), nx)))
        out.append((s(ost, tr) if tr != 0xFFFFFFFF else None, t, r))
    return out


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_a_conversa_original_fica(uma_vez):
    a = ler(next(p for p in (JOGO / "override").iterdir() if p.name.lower() == "dhjollde.dlg").read_bytes())
    d = ler(arq(uma_vez, "dhjollde.dlg"))
    assert arq(uma_vez, "uvlu1006.bcs")
    assert len(d) == len(a) + 2
    for q, (x, y) in enumerate(zip(a, d)):
        assert x[:2] == y[:2], q
        if q not in (25, 61, 62):
            assert x[2] == y[2], q
    # no 25 as respostas antigas ganham so a condicao; as novas pedem a vitoria
    for x, y in zip(a[25][2], d[25][2]):
        assert x[1] == y[1] and x[3:] == y[3:] and x[2] in y[2] and "IWDEET_IWD1_COMPLETE" in y[2]
    for q in (61, 62):
        assert d[q][2][:len(a[q][2])] == a[q][2]
    for q, k in ((25, 2), (61, 1), (62, 1)):
        assert len(d[q][2]) == len(a[q][2]) + k and all(VITORIA in r[2] for r in d[q][2][-k:])
    guerra, paz = d[-2:]
    assert guerra[0] is None and 'Global("IWDEET_HOW_COMPLETE","GLOBAL",1)' in paz[0]
    # "Vamos agora" faz o que as tres respostas originais fazem
    velhas = {(r[3], r[4]) for r in a[25][2] if "XP" in r[2]}
    assert {(r[3], r[4]) for r in guerra[2] if "XP" in r[2]} == velhas and len(velhas) == 3
    assert sum("uvlu1006" in r[3] for e in d for r in e[2]) == 5
    assert guerra[2][-1][4] == ("dhjollde", 24) and paz[2][-1][4] is None


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_ele_espera_na_taverna_sem_prender_ninguem(uma_vez, duas_vezes):
    (_, _, r), = ler(arq(uma_vez, "uvhjoll.dlg"))
    assert [x[4] for x in r] == [None, None] and 'StartCutSceneEx("idlu2109",FALSE)' in r[0][3] and not r[1][3]
    c = arq(uma_vez, "uvhjoll.cre")
    assert c[0x280:0x288].rstrip(b"\0") == b"uvhjoll" and c[0x2CC:0x2D4].rstrip(b"\0").lower() == b"uvhjoll"
    for n in ("id1006.bcs", "id2109.bcs", "uvlu1006.bcs", "uvhjoll.dlg"):
        assert b"UVHJOLT" in arq(uma_vez, n) and arq(uma_vez, n) == arq(duas_vezes, n), n
    # a casa dele so apaga a espera fora do minuto da viagem: sem isso ela apagava o 1 (posto antes de partir) ou o 2 (posto quando os colegas chegam primeiro), e ele sumia (partidas de 27/12)
    bloco = arq(uma_vez, "id2109.bcs").decode("latin-1").split("CR\n")[1]
    assert bloco.count('"GLOBALUVHJOLT"') == 2 and re.search(r'\n\d+ 0 1 0 0 "GLOBALUVHJOLP"|\n\d+ 0 1 0 0 "UVHJOLP"', bloco), bloco
    cena = arq(uma_vez, "uvlu1006.bcs")
    assert 0 < cena.index(b"UVHJOLP") < cena.index(b"UVHJOLT")
