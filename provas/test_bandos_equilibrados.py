"""Testes do bandos_equilibrados.py (P239, componente 2620). Com EET_COPIA=PASTA também mede numa cópia de verdade, só lendo."""
import os
import struct
import subprocess
import sys
from pathlib import Path

import pytest

import bandos_equilibrados as b
from pesos_dos_bandos import parte

KOB, OGR, ORC = "kobold_c", "ogregr", "orc01"


def cre(nome, poder, xp, tipo=1):
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<I", d, 8, nome)
    struct.pack_into("<II", d, 0x14, xp, poder)
    d[0x270], d[0x271] = 255, tipo
    return bytes(d)


def are(pontos, tipo=0x20, postos=(), sai=()):
    """pontos = [(lista, pesos ou None, base, máximo)]"""
    d = bytearray(0x11C)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<H", d, 0x48, tipo)
    struct.pack_into("<IH", d, 0x54, len(d), len(postos))
    for c in postos:
        z = len(d)
        d += bytes(272)
        d[z + 0x80:z + 0x88] = c.encode().ljust(8, b"\0")
    struct.pack_into("<HI", d, 0x5A, len(sai), len(d))
    for a in sai:
        z = len(d)
        d += bytes(196)
        struct.pack_into("<H", d, z + 0x20, 2)
        d[z + 0x38:z + 0x40] = a.encode().ljust(8, b"\0")
    struct.pack_into("<II", d, 0x60, len(d), len(pontos))
    for lista, pesos, base, mx in pontos:
        z = len(d)
        d += bytes(200)
        for j, c in enumerate(lista):
            d[z + 0x24 + 8 * j:z + 0x2C + 8 * j] = c.upper().encode().ljust(8, b"\0")
        for x, v in ((0x74, len(lista)), (0x76, base), (0x7A, 0xA1 if pesos else 1), (0x84, mx), (0x86, 1)):
            struct.pack_into("<H", d, z + x, v)
        if pesos:
            d[z + 0x98:z + 0x98 + len(pesos)] = bytes(pesos)
    return bytes(d)


class Falso:
    def __init__(self, areas, xp_ogro=30):
        cols = {"RDUndead": (100, ["mum"] * 5), "RDUndea2": (140, ["som"] * 5), "RDOrc": (40, [ORC] * 6), "RDUKOBO4": (1, [KOB] * 8), "RDUKOBO1": (1, ["kobf"] * 8),
                "RDUOGRO4": (1, [OGR] * 8), "RDUARAN4": (1, ["spidhu"] * 8)}
        t = ["2DA V1.0", "0", " " + " ".join(cols), "Difficulty " + " ".join(str(v[0]) for v in cols.values())]
        t += [f"{i + 1} " + " ".join(v[1][i] if i < len(v[1]) else "*" for v in cols.values()) for i in range(8)]
        self.a = {("spawngrp", "2da"): "\n".join(t).encode(), (KOB, "cre"): cre(1, 4, 7), ("kobf", "cre"): cre(1, 4, 5), (OGR, "cre"): cre(2, 8, xp_ogro), ("spidhu", "cre"): cre(3, 4, 7, 3),
                  (ORC, "cre"): cre(4, 8, 30), ("mum", "cre"): cre(5, 20, 100, 4), ("som", "cre"): cre(6, 20, 110, 4)}
        self.a |= {(n, "are"): d for n, d in areas.items()}

    def nomes(self, ext):
        return [n for n, x in self.a if x == ext]

    def ler(self, n, ext):
        return self.a[n.lower(), ext]


def mudar(areas, **k):
    j = b.Jogo(Falso(areas, **k))
    return j.mudar()


def test_baixar():
    assert b.baixar([90, 10, 10, 10, 10, 10]) == [50, 10, 10, 10, 10, 10]
    assert b.baixar([10, 60]) == [10, 15]
    assert parte(0x20, b.baixar([60, 10]), ["x", "y"])[0][1] <= b.TETO


def test_grupo_do_bg2_nao_e_nosso():
    assert b.NOSSO.fullmatch("rdukobo4") and not b.NOSSO.fullmatch("rdundea2") and not b.NOSSO.fullmatch("rdundead")


def test_varios_bandos_so_o_peso():
    f, areas = mudar({"bg1": are([(["rdukobo4", "rduaran4"], [90, 10], 534, 8), (["rdukobo4", "rduaran4"], [30, 30], 534, 8)])})
    assert [x["ponto"] for x in f] == [1] and f[0]["pesos"] == [15, 10] and list(areas) == ["bg1"]
    assert mudar(areas) == ([], {})  # de novo não muda nada


def test_quem_ja_mora_ali_entra_antes_do_vizinho():
    f, _ = mudar({"bg1": are([(["rdukobo4"], [30], 534, 8)], postos=["spidhu"], sai=["bg2"]), "bg2": are([], postos=[OGR])})
    assert [x[:7] for x in f[0]["depois"]] == ["rdukobo", "rduaran"] and f[0]["fonte"] == "rduaran: mora ali" and f[0]["pesos"] == [15, 10]


def test_vizinho_so_quando_a_area_nao_tem_ninguem():
    f, _ = mudar({"bg1": are([(["rdukobo4"], [30], 534, 8)], sai=["bg2"]), "bg2": are([], postos=["spidhu"])})
    assert f[0]["fonte"] == "rduaran: ao lado, bg2"
    f, _ = mudar({"bg1": are([(["rdukobo4"], [30], 534, 8)], sai=["bg2"]), "bg2": are([], postos=["spidhu"], tipo=1)})
    assert f[0]["depois"] is None and f[0]["motivo"] == b.SO_ELE  # masmorra não puxa quem vive ao ar livre


def test_quem_dobra_a_experiencia_fica_fora():
    f, areas = mudar({"bg1": are([(["rdukobo4"], [30], 534, 8)], postos=[OGR])}, xp_ogro=900)
    assert f[0]["depois"] is None and f[0]["motivo"] == b.PESADO and not areas


def test_grupo_do_jogo_ganha_verba_e_sai_um_so():
    f, areas = mudar({"ar1": are([(["rdundead"], None, 2, 6), (["rdundea2"], None, 2, 6), (["rdorc"], None, 2, 1)])})
    assert [x["ponto"] for x in f] == [1, 2] and f[0]["depois"] == ["rdundead", "rdundea2"]  # orc não entra na cripta, e o ponto dele não é tocado
    assert f[0]["base"] * b.SOMA_MENOR // 100 >= 140 and f[0]["maximo"] == 5
    j = b.Jogo(Falso(areas))
    assert j.conta(["rdundead", "rdundea2"], [1, 1], f[0]["base"], 5, 72) == (5.0, 525.0)
    assert j.conta(["rdundead", "rdundea2"], [1, 1], f[0]["base"], 5, 7) == (5.0, 500.0)  # sem verba: o motor troca pelo primeiro
    assert not j.mudar()[0]


def test_a_segunda_vez_nao_muda_nada_nem_com_vizinho_de_vizinho():
    mum, som = (["rdundead"], None, 2, 6), (["rdundea2"], None, 2, 6)
    f, areas = mudar({"ar1": are([mum], sai=["ar2"]), "ar2": are([mum], sai=["ar3"]), "ar3": are([som])})
    assert len(areas) == 3 and all(x["depois"] for x in f) and mudar(areas) == ([], {})


def test_so_mexe_no_ponto_que_mudou():
    d = are([(["rdukobo4", "rduaran4"], [30, 30], 534, 8), (["rdukobo4", "rduaran4"], [90, 10], 534, 8)])
    _, areas = mudar({"bg1": d})
    z = b.pontos(d)[1][1]
    n = areas["bg1"]
    assert len(n) == len(d) and n[:z] == d[:z] and {i - z for i in range(z, len(d)) if n[i] != d[i]} <= set(range(0x24, 0x7A)) | {0x84, 0x85} | set(range(0x98, 0xA2))


@pytest.mark.skipif(not os.environ.get("EET_COPIA"), reason="EET_COPIA=PASTA para medir numa cópia")
def test_na_copia(tmp_path):
    from lojas_itens import Leitor
    c = Path(os.environ["EET_COPIA"])
    p = subprocess.run([sys.executable, b.__file__, "montar", str(c), str(tmp_path / "m")], capture_output=True, text=True)
    assert p.returncode == 0, p.stdout + p.stderr
    novas = {x.stem: x.read_bytes() for x in (tmp_path / "m").iterdir()}
    leitor = Leitor(c)

    class Com:
        nomes = staticmethod(leitor.nomes)

        def ler(self, n, ext):
            return novas[n.lower()] if ext == "are" and n.lower() in novas else leitor.ler(n, ext)
    j = b.Jogo(Com())
    feitos, areas = j.mudar()
    assert not areas and all(r["motivo"] for r in feitos)
    for a, d in novas.items():
        velha = leitor.ler(a, "are")
        assert len(d) == len(velha)
        for _, z, lista in b.pontos(d):
            assert all(x in j.grupos for x in lista) or d[z:z + 200] == velha[z:z + 200]


def test_a_prova_em_partida_nao_corta_o_grupo_do_bg2():
    from provar_bandos_equilibrados import inteiro
    q = inteiro(lambda dif, poderes, verba: 2)
    assert q(100, [20] * 5, 160) == 5 and q(1, [4] * 8, 32) == 2


def test_a_decisao_da_area_sai_no_documento_so_quando_ela_esta_nele():
    r = {"area": "ar5202", "ponto": 1, "antes": ["rdundead"], "antes_pesos": [1], "depois": None, "fonte": "", "motivo": "m"}
    assert "**ar5202**: Fica, sem exceção" in b.documento(Path("x"), [r])
    assert "Pontos decididos" not in b.documento(Path("x"), [r | {"area": "ar0001"}])


def test_a_partida_entra_no_documento_so_com_as_areas_dele():
    r = {"area": "ar0202", "ponto": 1, "antes": ["rdundea2"], "antes_pesos": [1], "depois": None, "fonte": "", "motivo": "m"}
    doc = b.documento(Path("x"), [r])
    assert "1 das 1 áreas, 3 sorteios" in doc and "| ar0202 | rdundea2 2, rdundead 1 |" in doc and "| bg5201 |" not in doc
    assert "Visto em partida" not in b.documento(Path("x"), [r | {"area": "ar0001"}])


def test_a_area_da_prova_fica_so_com_os_pontos():
    import struct

    import provar_bandos_equilibrados as p
    d = bytearray(range(1, 201)) * 4
    struct.pack_into("<II", d, 0x60, 300, 2)  # dois pontos de encontro
    a, f, c = p.vazia(lambda d, m, gs: (bytes(d), {"x": b""}, {"y": 1}))(d, None, None)
    assert struct.unpack_from("<HH", a, 0x58) == (0, 0) and a[0x94:0x9C] == bytes(8) and (f, c) == ({"x": b""}, {"y": 1})
    assert all(struct.unpack_from("<IHH", a, z + 0x88) == (0xFFFFFFFF, 100, 100) for z in (300, 500))
    pode = {*range(0x58, 0x5C), *range(0x94, 0x9C), *range(300 + 0x88, 300 + 0x90), *range(500 + 0x88, 500 + 0x90)}
    assert {i for i in range(len(d)) if a[i] != d[i]} <= pode


def test_manso_so_perde_o_roteiro_e_a_inimizade():
    import provar_bandos_equilibrados as p
    d = bytes([7]) * 0x2D4
    z = p.manso(d)
    assert len(z) == len(d) and z[0x270] == 128 and {i for i in range(len(d)) if z[i] != d[i]} == {*range(0x248, 0x271)}
    assert p.vazia(lambda *_: (bytes(400), {"x.cre": d}, {}), True)(None, None, None)[1] == {"x.cre": z}
