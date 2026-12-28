"""P299 e P300: o 2000 no WeiDU de verdade, num rascunho so com o que ele toca. Confere os 87 itens byte a byte de regra, os icones, as lojas, a TOOLTIP e rodar duas vezes"""
import os
import re
import shutil
import struct
import subprocess
from pathlib import Path

import gerar_arremesso as ga
import pytest
from arremesso_variantes import ELEMENTOS, variante
from lojas_itens import Leitor, ler_sto, ler_tlk

COPIA = Path.home() / "Jogos/_prova-1980"
MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"


def test_conta():
    n = ga.novos()
    armas = [x for x in n if x[1] not in ga.LANCADOR]
    assert (len(armas), len(n) - len(armas), len({c for c, *_ in n})) == (63, 24, 87)
    assert all(len(c) <= 7 for c, *_ in n)


def test_preco_sobe():
    """nenhum degrau custa menos que o de baixo, e o elemento custa mais que o liso do mesmo degrau"""
    for t in ga.FORMA:
        liso = [ga.preco(t, e, None) for e in (1, 2, 3, 4)]
        com = [ga.preco(t, e, ga.FOGO) for e in (1, 2, 3)]
        assert liso == sorted(set(liso)) and com == sorted(set(com)) and all(c > p for c, p in zip(com, liso)), t


def test_gemeas_no_tph():
    """o .tph gravado traz o preco de cada copia do 1970, e so os dois martelos de hoje tem copia"""
    assert ga.GEMEAS == {"uvj465": 30, "uvj466": 52}
    s = ga.TPH.read_text(encoding="utf-8")
    assert dict(re.findall(r"~(uvj\d+)\.itm~ ~override~ WRITE_LONG 0x34 (\d+)", s)) == {i: str(p) for i, p in ga.GEMEAS.items()}


def test_gemea_custa_o_do_original(jogo):
    _, fim, _, _ = jogo
    for f in fim:
        assert {i: u("I", f[f"{i}.itm"], 0x34) for i in ga.GEMEAS} == ga.GEMEAS


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    if not (COPIA / "chitin.key").exists():
        pytest.skip("precisa do jogo")
    t = tmp_path_factory.mktemp("arremesso")
    for d in ("override", "lang/en_US", "lang/pt_BR", "univo_eet/lib", "univo_eet/tra/pt_br"):
        (t / d).mkdir(parents=True)
    (t / "data").symlink_to((COPIA / "data").resolve())
    shutil.copy(COPIA / "chitin.key", t)
    for f in ("dialog.tlk", "dialogf.tlk"):
        shutil.copy(COPIA / "lang/pt_BR" / f, t / "lang/pt_BR" / f)
    os.symlink((COPIA / "lang/pt_BR/dialog.tlk").resolve(), t / "lang/en_US/dialog.tlk")
    for q in (COPIA / "override").iterdir():
        if q.suffix.lower() == ".ids":
            shutil.copy(q, t / "override" / q.name.lower())
    l = Leitor(COPIA)
    s = ga.TPH.read_text(encoding="utf-8")
    lojas = {x for g in re.findall(r"ACTION_FOR_EACH uv_s IN ([^\n]*) BEGIN", s) for x in g.split()}
    itens = {i for x in ga.LISO.values() for i in x} | set(ga.TEM.values()) | set(ga.ARMAS_DE_TIRO) | {"arow09"} | set(ga.GEMEAS)
    for n, e in [(i, "itm") for i in itens] + [(i, "sto") for i in lojas] + [("tooltip", "2da")] + [(i, "bam") for f in ga.FORMA.values() for i in f[2:4] if i]:
        (t / f"override/{n}.{e}").write_bytes(l.ler(n, e))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    for f in ("arremesso.tph", "vender.tpa"):
        shutil.copy(MOD / "lib" / f, t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/arremesso.tph~\n"
    (t / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~univo~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc, encoding="utf-8")
    (t / "WeiDU.log").touch()
    fim = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "univo_eet/univo_eet.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "WARNING" not in r.stdout and "ERROR" not in r.stdout, r.stdout[-1500:]
        fim.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()})
    return antes, fim, ler_tlk(t / "lang/pt_BR/dialog.tlk"), lojas


def u(f, d, o):
    return struct.unpack_from("<" + f, d, o)[0]


def test_itens(jogo):
    antes, fim, tlk, _ = jogo
    el = {v: k for k, v in ELEMENTOS.items()}
    for c, t, e, x in ga.novos():
        d, base = fim[0][f"{c}.itm"], antes[f"{ga.FORMA[t][1]}.itm"]
        assert variante(d) == (t, e, (x,) if x else ()), c
        assert u("I", d, 0x34) == ga.preco(t, e, x) and u("H", d, 0x38) == u("H", base, 0x38) and u("I", d, 0x18) & 0x40, c
        assert d[0x1E:0x22] == base[0x1E:0x22], c  # quem pode usar e o mesmo da base
        assert tlk[u("i", d, 0xC)].replace("\r", "") == ga.nome(t, e, x)
        texto = tlk[u("i", d, 0x54)].replace("\r", "")
        assert texto == ga.descricao(t, e, x)
        ha, n, fx = u("I", d, 0x64), u("H", d, 0x68), u("I", d, 0x6A)
        assert n == u("H", base, 0x68)
        for i in range(n):
            a = ha + 56 * i
            longe = d[a] == 2
            dado = f"{d[a + 24]}d{d[a + 22]}{ga.soma(u('h', d, a + 26))}"
            assert u("h", d, a + 20) == e, c
            assert (f"Dano (arremessado): {dado}" if longe else f"Dano (corpo a corpo): {dado}") in texto or t not in ga.FICHA and f"Dano: {dado}" in texto, (c, dado)
            fxs = [fx + 48 * k for k in range(u("H", d, a + 32), u("H", d, a + 32) + u("H", d, a + 30))]
            danos = [(d[k + 2], u("I", d, k + 4), u("I", d, k + 8), d[k + 12], d[k + 13], d[k + 18], d[k + 19], u("I", d, k + 28), u("I", d, k + 32), u("I", d, k + 36)) for k in fxs if u("H", d, k) == 12]
            assert danos == ([(2, 0, el[x] << 16, 1, 0, 100, 0, 1, 6, 1)] if x and longe else []), c
        if t not in ga.LANCADOR:
            g, q = u("H", d, 0x6E), u("H", d, 0x70)
            cores = [(u("I", d, fx + 48 * k + 8), u("I", d, fx + 48 * k + 4)) for k in range(g, g + q) if u("H", d, fx + 48 * k) == 7]
            assert [v for p, v in cores if p == 21] == [ga.ELEMENTO[x][2] if x else ga.LISO_COR[e][0]] and len([1 for p, _ in cores if p == 20]) == 1, c
        for ico in {d[0x3A:0x42].split(b"\0")[0].decode()} | {d[ha + 56 * i + 4:ha + 56 * i + 12].split(b"\0")[0].decode() for i in range(n)}:
            b = fim[0][f"{ico}.bam"]
            assert ico.startswith(c) and b[:8] == b"BAM V1  ", (c, ico)


def test_icones(jogo):
    """cada icone e so dele, e o fundo e a sombra ficam como eram"""
    _, fim, _, _ = jogo
    b = {n: d for n, d in fim[0].items() if n.startswith("uvr") and n.endswith(".bam")}
    assert len(b) == 87 + 28 - 2 and len(set(b.values())) == len(b)  # 14 machados e 12 martelos tem o do botao a parte


def test_so_o_pedido(jogo):
    antes, fim, _, lojas = jogo
    assert set(antes) - set(fim[0]) <= {"add_spell.ids"}  # temporario do proprio WeiDU
    mudou = {n for n, d in antes.items() if fim[0].get(n, d) != d}
    assert {n for n in mudou if n.endswith(".itm")} <= {f"{i}.itm" for i in ga.REPRECO | ga.GEMEAS}
    for i in ga.REPRECO | ga.GEMEAS:
        a, d = bytearray(antes[f"{i}.itm"]), fim[0][f"{i}.itm"]
        a[0x34:0x38] = d[0x34:0x38]
        assert bytes(a) == d
    assert mudou <= {f"{i}.itm" for i in ga.REPRECO | ga.GEMEAS} | {f"{s}.sto" for s in lojas} | {"tooltip.2da"}


def test_lojas(jogo):
    antes, fim, _, lojas = jogo
    for s in lojas:
        a, d = ler_sto(antes[f"{s}.sto"])[2], ler_sto(fim[0][f"{s}.sto"])[2]
        assert [i for i, *_ in d[:len(a)]] == [i for i, *_ in a] and all(y[1:] == x[1:] or y[2] for x, y in zip(a, d)), s  # nada sai nem encolhe
        novo = [i for i, *_ in d[len(a):]]
        assert len(set(novo)) == len(novo) and not set(novo) & {i for i, *_ in a}, s


def test_tooltip(jogo):
    antes, fim, _, _ = jogo
    a, d = (x["tooltip.2da"].decode("latin1").replace("\r", "").split("\n") for x in (antes, fim[0]))
    linhas = {x.split()[0].lower(): x.split()[1:] for x in d if x.split()}
    assert [x for x in a if x not in d] == []
    dois = [c for c, t, *_ in ga.novos() if t in ga.FICHA] + ["uvdagg2", "uvaxe2", "uvhamm2", "uvsper1", "uvsper2"]
    assert [c for c in dois if len(linhas.get(c, ())) != 4 or "-1" in linhas[c][:2]] == []


def test_duas_vezes(jogo):
    _, fim, _, _ = jogo
    assert [n for n in fim[0] if n.endswith((".sto", ".bam", ".2da")) and fim[0][n] != fim[1][n]] == []
    assert set(fim[0]) == set(fim[1])
