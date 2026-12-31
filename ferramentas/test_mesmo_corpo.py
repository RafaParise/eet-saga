"""test_mesmo_corpo.py - componente 2650 com o WeiDU de verdade: na ficha so o numero do corpo muda, o corpo novo e o gemeo no passo do velho, quem fica fica, e rodar de novo nao muda nada"""
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesmo_corpo as mc  # noqa: E402
import provar_passo  # noqa: E402
from mini_weidu import instalar  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402

PRECISA = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
TEXTO = mc.TPH.read_text(encoding="utf-8")
TROCA = {n: int(c, 16) for n, c in re.findall(r"~(\w+)~ => (0x\w+)", TEXTO)}
GEMEO = {int(a, 16): int(b, 16) for a, b in re.findall(r"(?<!~ => )\b(0x\w{4}) => (0x\w{4})", TEXTO)}


NOVO = {a: (b, n, *map(int, x)) for a, b, n, *x in re.findall(r"~(\w{4})~, ~(\w{4})~, ~(\w+)~, ~(\d+)~, ~(\d+)~ => (\d+)", TEXTO)}


def inis(l):
    return {f"{b}.ini": provar_passo.corpo(l, int(b, 16)).encode("latin1") for b, *_ in NOVO.values()}


def corpo(b):
    return struct.unpack_from("<I", b, 0x28)[0]


@PRECISA
def test_componente(tmp_path):
    from lojas_itens import Leitor
    l = Leitor(COPIA)
    tem = {n: l.ler(n, "cre") for n in (*TROCA, "61lothar", "61dlotha")}
    tem = {n: b for n, b in tem.items() if b}
    copias = {"uvx90001": tem["elemeart"], "uvz90002": tem["goblin"]}  # copia de ficha, de numero que a lista nao conhece
    assert set(TROCA.values()) == set(GEMEO) and {TROCA[n] for n in tem if n in TROCA} == set(GEMEO)  # os onze pares, menos o dragao, que ninguem usa
    t = tmp_path / "a"
    t.mkdir()
    instalar(t, "mesmo_corpo.tph", [(n, "cre") for n in tem] + [("animate", "ids")], prontos={**inis(l), **{f"{n}.cre": b for n, b in copias.items()}})
    agora = {n: (t / f"override/{n}.cre").read_bytes() for n in tem}
    for n, b in tem.items():
        espera = GEMEO[TROCA[n]] if n in TROCA and corpo(b) == TROCA[n] else corpo(b)
        assert corpo(agora[n]) == espera and agora[n][:0x28] + agora[n][0x2C:] == b[:0x28] + b[0x2C:], n
    assert sum(agora[n] != b for n, b in tem.items()) > 150
    assert {n: corpo((t / f"override/{n}.cre").read_bytes()) for n in copias} == {"uvx90001": 0x7F6B, "uvz90002": 0xE400}
    tira = lambda x: re.sub(r"(?m)^(move_scale|ellipse|personal_space)=\d+", r"\1=", x)
    for n, (base, nome, passo, circulo, espaco) in NOVO.items():
        novo, velho = ((t / f"override/{x}.ini").read_bytes().decode("latin1") for x in (n, base))
        assert [int(v) for v in re.findall(r"(?m)^(?:move_scale|ellipse|personal_space)=(\d+)", novo)] == [passo, circulo, espaco] and tira(novo) == tira(velho) and novo != velho, n
    nomes = (t / "override/animate.ids").read_text("latin1")
    assert all(len(re.findall(rf"(?mi)^0x{n} {x[1]}\s*$", nomes)) == 1 for n, x in NOVO.items())
    # de novo, por cima, e com uma ficha que outro componente ja levou para outro corpo
    outra = bytearray(agora["golemiro"])
    struct.pack_into("<I", outra, 0x28, 0x7F07)
    (t / "override/golemiro.cre").write_bytes(outra)
    (t / "n").mkdir()
    (t / "n/n.tp2").write_text((t / "m/m.tp2").read_text(encoding="utf-8").replace("m/backup", "n/backup"), encoding="utf-8")
    s = subprocess.run(["weidu", "n/n.tp2", "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--force-install", "0"], cwd=t, capture_output=True, text=True, timeout=100)
    assert "SUCCESSFULLY INSTALLED" in s.stdout, s.stdout[-800:]
    assert all((t / f"override/{n}.cre").read_bytes() == (bytes(outra) if n == "golemiro" else agora[n]) for n in tem)
    assert (t / "override/animate.ids").read_text("latin1") == nomes


def test_numeros_novos():
    assert {int(n, 16) for n in NOVO} == set(mc.NOVOS.values()) == set(GEMEO.values()) - {0x7F04, 0xE400, 0xE410, 0xE420, 0xE430}
    assert not set(range(0x7F63, 0x7F6B)) & set(mc.NOVOS.values())  # estes sao do 2640
    assert all(x[1].startswith(mc.ma.PASSO_PROPRIO) for x in NOVO.values())


@PRECISA
def test_numero_que_ja_e_de_outro(tmp_path):
    from lojas_itens import Leitor
    l = Leitor(COPIA)
    with pytest.raises(AssertionError, match="ja e de outro"):
        instalar(tmp_path, "mesmo_corpo.tph", [("animate", "ids")], prontos={**inis(l), "7f6b.ini": inis(l)["7300.ini"]})


def test_o_que_o_gemeo_nao_desenha():
    giga = {"tipo": "monster", "resref": "mfig"}
    bams = ["mfigg1", "mfigg1wh", "mfigg1ax", "mgo1a1", "mgo2a1", "mgo2a4"]
    assert mc.nao_desenha(giga, bams, [(19, "SS"), (21, "WH"), (0, "")]) == ["SS"]
    assert mc.nao_desenha({"tipo": "monster_icewind", "resref": "mgo1"}, bams, [(25, "AX"), (15, "BW")]) == ["BW"]
    assert mc.nao_desenha({"tipo": "monster_icewind", "resref": "mgo2"}, bams, [(15, "BW"), (16, "DD")]) == []


def test_quem_fica_tem_motivo():
    motivos = json.loads(mc.MOTIVOS.read_text(encoding="utf-8"))
    ficam = {k[6:] for k in motivos if k.startswith("ficha:")}
    assert {"61lothar", "61dlotha"} <= ficam and not ficam & set(TROCA)  # os outros motivos por ficha sao do corpos_restantes.py
    x = {"a": (1, "A", [], []), "61lothar": (1, "L", [], ["SS"]), "b": (0x7F6D, "B", [], ["SS"]), "c": (0x7F6D, "C", [], [])}
    velho, gemeo = ({"move_scale": p, "ellipse": c, "personal_space": e, "resref": r, "tipo": "monster"} for p, c, e, r in (("7", "48", "3", "mgfi"), ("9", "32", "5", "mfig")))
    certo = {**velho, "resref": "mfig"}
    nomes, par = {1: "GIANT_FIRE_IWD", 0x7F6D: "UV_PASSO_GIANT_FIRE"}, {1: (2, "GIANT_FIRE")}
    assert mc.sobras(nomes, par, x, {1: velho, 2: gemeo, 0x7F6D: certo}, motivos) == ["a (A): GIANT_FIRE_IWD", "b (B): o corpo novo nao mostra SS"]
    ruins = mc.sobras({1: "GIANT_FIRE_IWD"}, par, {}, {1: velho, 2: gemeo, 0x7F6D: gemeo}, motivos)
    assert len(ruins) == 2 and "animate.ids" in ruins[0] and "devia ser" in ruins[1]


def test_gemeos_e_armas():
    assert mc.gemeos({1: "X_IWD", 2: "X", 3: "SO_IWD"}) == {1: (2, "X")}
    b = bytearray(0x400)
    struct.pack_into("<II", b, 0x2B8, 0x300, 0x380)
    struct.pack_into("<40h", b, 0x300, *([-1] * 9 + [0, -1, 1, -1] + [-1] * 27))
    b[0x380:0x388], b[0x394:0x39C] = b"SW1H01\0\0", b"SUMIU\0\0\0"
    i = bytearray(0x72)
    i[:4], i[0x22:0x24] = b"ITM ", b"ss"
    struct.pack_into("<H", i, 0x1C, 20)
    assert mc.armas_da_ficha(bytes(b), lambda n: bytes(i) if n == "sw1h01" else b"") == [(20, "SS")]
