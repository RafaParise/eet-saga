"""pontos_sem_volta: o grafo em miniatura e, com o jogo a mao, as passagens que todo mundo sabe que existem"""
import os
import struct
from pathlib import Path

import pytest

import pontos_sem_volta as p

JOGO = Path(os.environ.get("EET_JOGO", Path.home() / "Jogos/_prova-iwd2ui"))


def acao(n, textos, quem=0, num="0 0 0 0 0"):
    vazio = '0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'
    return f'AC\n{n}OB\n0 0 0 0 0 0 0 {quem} 0 0 0 0 ""OB\nOB\n{vazio}OB\n{vazio}{num}' + " ".join(f'"{x}"' for x in textos) + " AC\n"


def test_acao_de_roteiro_nao_confunde_nome_de_criatura_com_area():
    t = acao(110, ["AR0602", ""]).replace('""OB', '"Imoen2"OB', 1) + acao(374, ["BG4800", ""], num="2 0 0 0 0")
    assert [x[:2] for x in p.acoes_bcs(t)] == [(110, ["ar0602", ""]), (374, ["bg4800", ""])]
    assert list(p.acoes_bcs(t))[1][2][0] == 2


def test_acao_de_conversa_com_ponto_e_marca():
    t = 'SetGlobal("X","GLOBAL",1)\nLeaveAreaLUA("AR0500","",[12.34],0)\nStartCutSceneEx("idshcut1",TRUE)\nRemoveWorldmapAreaFlag("BG4800",2)'
    assert [x[:2] for x in p.acoes_dlg(t)] == [(110, ["ar0500", ""]), (120, ["idshcut1"]), (374, ["bg4800"])]


def test_porta_e_so_a_regiao_de_viagem():
    d = bytearray(0x200 + 2 * 0xC4)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<I", d, 0x5C, 0x200)
    struct.pack_into("<H", d, 0x5A, 2)
    for i, tipo in enumerate((2, 1)):
        struct.pack_into("<H", d, 0x200 + i * 0xC4 + 0x20, tipo)
        d[0x200 + i * 0xC4 + 0x38:][:0] = b""
        d[0x200 + i * 0xC4 + 0x38:0x200 + i * 0xC4 + 0x3E] = b"AR000" + str(i + 1).encode()
    assert p.portas(bytes(d)) == {"ar0001"}


def r(porta=(), mapa=(), cena=()):
    return {"porta": set(porta), "mapa": set(mapa), "cena": {c: {"x.bcs"} for c in cena}, "comeco": set(), "areas": set("abc")}


@pytest.mark.parametrize("volta, esperado", [({}, "nunca"), ({"porta": [("b", "a")]}, None), ({"mapa": [("b", "a")]}, "so pelo mapa"), ({"cena": [("b", "a")]}, "so por cena")])
def test_sem_volta(volta, esperado):
    x = {k: list(v) for k, v in volta.items()}
    x["cena"] = [("a", "b")] + x.get("cena", [])
    achou = [i[3] for i in p.sem_volta(r(**x)) if i[:2] == ("a", "b")]
    assert achou == ([esperado] if esperado else [])


def test_volta_por_caminho_comprido_conta():
    assert [i for i in p.sem_volta(r(porta=[("b", "c"), ("c", "a")], cena=[("a", "b")])) if i[0] == "a"] == []


def test_sala_de_teste_que_ninguem_alcanca_nao_entra():
    x = r(porta=[("a", "b")], cena=[("b", "c"), ("z", "a")]) | {"comeco": {"a"}, "areas": set("abcz")}
    assert p.soltas(x) == {"z"}
    assert [i[:2] for i in p.sem_volta(x)] == [("b", "c")]


def test_dono_da_cena_e_quem_chega_primeiro():
    d = p.donos({"praca": {"mago"}, "longe": {"padre"}}, {"padre": {"mago"}, "mago": {"cena"}})
    assert d == {"mago": {"praca"}, "cena": {"praca"}, "padre": {"longe"}}


def test_linhas_da_area_dizem_se_ha_volta():
    r = {"porta": {("a", "b"), ("b", "a"), ("b", "c")}, "mapa": {("c", "d"), ("d", "c")}, "cena": {("c", "b"): {"y.bcs", "x.dlg"}, ("d", "z"): {"f.bcs"}, ("*", "a"): {"g.bcs"}}}
    x = p.linhas_area(r)
    assert x["a"] == ["PORTA a > b", "PORTA b > a", "CENA * > a (g.bcs)"]
    assert "PORTA b > c VOLTA SO POR CENA" in x["c"] and "CENA c > b (x.dlg, y.bcs)" in x["c"]
    assert x["z"] == ["CENA d > z SEM VOLTA (f.bcs)"] and "*" not in x


@pytest.mark.skipif(not (JOGO / "chitin.key").is_file(), reason="sem a copia do jogo")
def test_passagens_conhecidas_do_jogo():
    x = p.levantar(p.Leitor(JOGO))
    e = p.entre_jogos(x)
    for de, para in (("BG1", "IWD1"), ("IWD1", "BG1"), ("BG2", "IWD2"), ("IWD2", "BG2"), ("SoD", "BG2"), ("BG1", "SoD"), ("BP", "BG1")):
        assert e[de, para]["cena"], (de, para)
    assert p.soltas(x) >= {"ar0015"} and not p.soltas(x) & {"ar0406", "bg1001", "id1000", "iw1000", "ar4500"}
    assert ("bg4800", "ar0020") in x["mapa"] and ("ar0020", "bg4800") in x["mapa"]
    assert ("bg4800", 2) in {(a, f) for q, _, a, f in x["fecha"] if q == "ar0602.bcs"}
    assert ("ar0602", "ar0406") not in x["porta"]
