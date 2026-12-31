"""test_corpos_restantes.py - P377, depois do 2650, com o WeiDU de verdade: so o numero do corpo muda, o corpo novo e o desenho certo no passo do velho, a copia segue a dona, e rodar de novo nao muda nada"""
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpos_restantes as cr  # noqa: E402
import mesma_aparencia as ma  # noqa: E402
import provar_passo  # noqa: E402
from mini_weidu import instalar  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402

PRECISA = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
TROCAS, NOVOS = cr.do_tph(cr.TPH.read_text(encoding="utf-8"))
MOTIVOS = json.loads(cr.mc.MOTIVOS.read_text(encoding="utf-8"))


def corpo(b, novo=None):
    if novo is None:
        return struct.unpack_from("<I", b, 0x28)[0]
    return b[:0x28] + struct.pack("<I", novo) + b[0x2C:]


@PRECISA
def test_componente(tmp_path):
    from lojas_itens import Leitor
    l = Leitor(COPIA)
    tem = {n: corpo(b, de) for n, (de, _) in TROCAS.items() if (b := l.ler(n, "cre"))}  # a copia do teste nao tem o 2650: o corpo de hoje e o da lista
    assert len(tem) > 150
    copias = {"uvx90001": tem["wspir"], "uvz90002": corpo(tem["wspir"], 0x7F07), "uvy90003": l.ler("wolf", "cre")}  # a copia; a que ja mudou; um lobo comum, de mesmo corpo e outro nome
    copias = {n: b for n, b in copias.items() if b}
    assert len(copias) == 3 and corpo(copias["uvy90003"]) == corpo(tem["wspir"])
    inis = {f"{g:04x}.ini": provar_passo.corpo(l, g).encode("latin1") for g, *_ in NOVOS.values()}
    t = tmp_path / "a"
    t.mkdir()
    instalar(t, "corpos_restantes.tph", [("animate", "ids")], prontos={**inis, **{f"{n}.cre": b for n, b in {**tem, **copias}.items()}})
    le = lambda n: (t / f"override/{n}.cre").read_bytes()
    assert all(le(n) == corpo(b, TROCAS[n][1]) for n, b in tem.items())
    assert [corpo(le(n)) for n in copias] == [TROCAS["wspir"][1], 0x7F07, corpo(copias["uvy90003"])]
    tira = lambda x: re.sub(r"(?m)^(move_scale|ellipse|personal_space)=\d+", r"\1=", x)
    for n, (g, _, m) in NOVOS.items():
        novo, velho = ((t / f"override/{x:04x}.ini").read_bytes().decode("latin1") for x in (n, g))
        assert cr.medidas(cr.mc.ler_ini(novo)) == m and tira(novo) == tira(velho) and novo != velho, hex(n)
    nomes = (t / "override/animate.ids").read_text("latin1")
    assert all(len(re.findall(rf"(?mi)^0x{n:04x} {x[1]}\s*$", nomes)) == 1 for n, x in NOVOS.items())
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    (t / "n").mkdir()
    (t / "n/n.tp2").write_text((t / "m/m.tp2").read_text(encoding="utf-8").replace("m/backup", "n/backup"), encoding="utf-8")
    s = subprocess.run(["weidu", "n/n.tp2", "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--force-install", "0"], cwd=t, capture_output=True, text=True, timeout=100)
    assert "SUCCESSFULLY INSTALLED" in s.stdout, s.stdout[-800:]
    assert {p.name: p.read_bytes() for p in (t / "override").iterdir() if p.name in antes} == antes


def test_a_lista_e_os_motivos_nao_brigam():
    lista = json.loads(cr.LISTA.read_text(encoding="utf-8"))
    assert len({(ma.chave(n), d) for n, d, _ in lista}) == len(lista)
    assert not [x for x in lista if f"{ma.chave(x[0])}|{x[1]}" in MOTIVOS]  # ou troca, ou tem motivo
    alvo = {(ma.chave(n), p) for n, _, p in lista}
    assert not [x for x in lista if (ma.chave(x[0]), x[1]) in alvo]  # nenhum corpo e certo e errado para o mesmo nome
    assert not [n for n in TROCAS if f"ficha:{n}" in MOTIVOS]
    assert not set(NOVOS) & set(cr.mc.NOVOS.values()) and all(n >> 8 == g >> 8 for n, (g, *_) in NOVOS.items())


def test_planejar():
    f = lambda n, nome, c: (n, nome, "BG2", c)
    ini = lambda p: {"move_scale": p, "ellipse": "16", "personal_space": "3", "resref": "x", "tipo": "monster"}
    fichas = [f("a", "Troll", "PEQ"), f("b", "Troll", "PEQ"), f("c", "Troll", "IGUAL"), f("uvx1", "Troll", "PEQ"), f("d", "Ogro", "PEQ")]
    t, n, fica = cr.planejar([("Troll", "PEQ", "GR"), ("Troll", "IGUAL", "GR")], fichas, {"PEQ": 0x7100, "IGUAL": 0x7101, "GR": 0x72FF}, {"PEQ": ini("4"), "IGUAL": ini("9"), "GR": ini("9")},
                             {0x7100, 0x7101, 0x72FF, 0x7200}, lambda x, p: ["BW"] if x == "b" else [])
    assert t == {"a": (0x7100, 0x7201, "Troll", "GR"), "c": (0x7101, 0x72FF, "Troll", "GR")}  # 0x7200 esta em uso; a copia uvx fica para o .tph
    assert n == {0x7201: (0x72FF, "UV_PASSO_GR__4_16_3", ("4", "16", "3"))} and fica == {"b": ("GR", ["BW"])}
    assert ma.desenho(n[0x7201][1]) == "GR" and ma.desenho("UV_PASSO_X") == "X" and ma.desenho("OGRE") == "OGRE"


def test_o_passo_medido_em_partida_vale_mais_que_o_do_ini():
    ini = lambda p: {"move_scale": p, "ellipse": "24", "personal_space": "3", "resref": "x", "tipo": "monster_old"}
    _, n, _ = cr.planejar([("Tazok", "OROG_CHIEFTAIN", "HALF_OGRE")], [("a", "Tazok", "BG1", "OROG_CHIEFTAIN")], {"OROG_CHIEFTAIN": 0xE720, "HALF_OGRE": 0x7000},
                          {"OROG_CHIEFTAIN": ini("6"), "HALF_OGRE": ini("9")}, {0xE720, 0x7000}, lambda x, p: [])
    assert n == {0x7010: (0x7000, "UV_PASSO_HALF_OGRE__7_24_3", ("7", "24", "3"))}


def test_no_monster_old_o_ultimo_digito_fica():
    assert cr.numero_livre(0x7702, {0x7702, 0x7703, 0x7712}, "monster_old") == 0x7722 and cr.numero_livre(0x7702, {0x7703}, "monster") == 0x7704


@PRECISA
def test_todo_monster_old_do_tph_guarda_o_ultimo_digito():
    from lojas_itens import Leitor
    l = Leitor(COPIA)
    velhos = {n: g for n, (g, *_) in NOVOS.items() if cr.mc.ler_ini(provar_passo.corpo(l, g))["tipo"] == "monster_old"}
    assert len(velhos) == 7 and not [hex(n) for n, g in velhos.items() if n & 0xF != g & 0xF]
