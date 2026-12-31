"""itens_da_equipe.tph (2660) com o WeiDU de verdade num jogo de mentira: os 41 itens, as fichas, os dois montes e o roteiro; instalar de novo da no mesmo; o do 730 nao muda"""
import json
import os
import shutil
import struct
import subprocess
from pathlib import Path

import gerar_itens_da_equipe as g
import itens_da_equipe_certos as c
import objetos_das_biografias as o
import pytest
from conferir_arsenal import monte
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-congelada"))
MOD = o.RAIZ / "mods/univo_eet"
ITENS = o.ler()[4]
MONTE = json.loads((o.DADOS / "monte.json").read_text(encoding="utf-8"))["monte"]
pytestmark = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")


@pytest.fixture(scope="module")
def l():
    return Leitor(COPIA)


def montar(t, l):
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "characters"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    for x in ("dialog.tlk", "dialogf.tlk"):
        subprocess.run(["cp", "--reflink=auto", COPIA / "lang/pt_BR" / x, t / "lang/pt_BR"], check=True)
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in {x[a] for x in ITENS.values() for a in ("base", "icone") if x[a]}:
        d = l.ler(n, "itm")
        (t / f"override/{n}.itm").write_bytes(d)
        if b := l.ler(c.res(d, 0x58), "bam"):
            (t / f"override/{c.res(d, 0x58)}.bam").write_bytes(b)
    for n in ("oh9310.are", "oh9310.bcs", "kitlist.2da", *(f"{x}.ids" for x in ("trigger", "action", "object", "boolean", "ea", "general", "race", "class", "specific", "gender", "align", "areatype", "itemflag", "soundoff"))):
        if d := l.ler(*n.split(".")):
            (t / f"override/{n}").write_bytes(d)
    for f in (COPIA / "characters").iterdir():
        shutil.copy(f, t / "characters")
    shutil.copy(MOD / "lib/itens_da_equipe.tph", t / "univo_eet/lib")
    assert g.main([str(COPIA), "--mod", str(t / "univo_eet")]) == 0
    inc = "LOAD_TRA ~univo_eet/itens_da_equipe/textos.tra~\nINCLUDE ~univo_eet/lib/itens_da_equipe.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()


def weidu(t, *k):
    r = subprocess.run(["weidu", "m.tp2", *k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=300)
    return r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-3000:]


def estado(t):
    return {f"{p.parent.name}/{p.name.lower()}": p.read_bytes() for d in ("override", "characters") for p in (t / d).iterdir()}


def test_instala_duas_vezes_e_desfaz(tmp_path, l):
    montar(tmp_path, l)
    antes, pessoas = estado(tmp_path), sorted(p.name for p in (tmp_path / "characters").iterdir())
    assert len(list(c.faltas(Leitor(tmp_path), tmp_path, ITENS, MONTE))) > 41  # sem o componente, tudo reprova
    voltas = []
    for k in ("0", "1"):
        ok, saida = weidu(tmp_path, "--force-install", k)
        assert ok, saida
        voltas.append(estado(tmp_path))
    assert list(c.faltas(Leitor(tmp_path), tmp_path, ITENS, MONTE)) == []
    dif = {n for n in voltas[0].keys() | voltas[1].keys() if voltas[0].get(n) != voltas[1].get(n)}
    assert not dif
    assert sorted(p.name for p in (tmp_path / "characters").iterdir()) == pessoas  # OBBLADE.CHR nao ganha irmao em minusculas
    assert monte(voltas[0]["override/oh9310.are"]) == monte(antes["override/oh9310.are"])
    mudou = {n for n in antes if voltas[0][n] != antes[n]}
    assert mudou == {"override/oh9310.are", "override/oh9310.bcs", *(f"characters/{n.lower()}.chr" for n in o.QUEM)}
    ok, saida = weidu(tmp_path, "--force-uninstall", "1", "--force-uninstall", "0")
    assert ok, saida
    fim = estado(tmp_path)
    assert {n: fim.get(n) for n in antes} == antes and not {n for n in fim if "/uv" in n and n not in antes}


def test_a_area_so_ganha_o_nosso_monte(tmp_path, l):
    """as outras tabelas da oh9310 andam juntas: atores, regioes, entradas e portas saem iguais"""
    montar(tmp_path, l)
    ok, saida = weidu(tmp_path, "--force-install", "0")
    assert ok, saida
    a, z = l.ler("oh9310", "are"), (tmp_path / "override/oh9310.are").read_bytes()
    for onde, quantos, tam in ((0x54, 0x58, 272), (0x5C, 0x5A, 196), (0x60, 0x64, 200), (0x68, 0x6C, 104), (0xA8, 0xA4, 200), (0xB0, 0xAC, 76)):
        (pa,), (pz,) = struct.unpack_from("<I", a, onde), struct.unpack_from("<I", z, onde)
        n, = struct.unpack_from("<H", a, quantos)
        assert n == struct.unpack_from("<H", z, quantos)[0] and a[pa:pa + n * tam] == z[pz:pz + n * tam], hex(onde)


def test_ficha_sem_a_marca_da_biografia_para_em_vez_de_calar(tmp_path, l):
    montar(tmp_path, l)
    p = tmp_path / "characters/OGBERSER.chr"
    p.write_bytes(p.read_bytes().replace(b"UVBIO", b"UVXXX"))
    ok, saida = weidu(tmp_path, "--force-install", "0")
    assert not ok and "UVBIO" in saida


def test_o_que_esta_no_git_e_o_que_o_gerador_faz():
    pasta = MOD / g.PASTA
    assert (pasta / "dados.tph").read_text() == g.dados(ITENS, MONTE) and (pasta / "textos.tra").read_text() == g.textos(ITENS) and (pasta / "monte.baf").read_text() == g.roteiro()
