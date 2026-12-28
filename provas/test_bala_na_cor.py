"""bala_na_cor.tph (P295): cor igual na mao e no ar, imunidade igual a do tiro antigo, e nada mais muda"""
import re
import struct
import sys
from pathlib import Path

import pytest
import roteiro_consertado as rc

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from chave_jogo import K  # noqa: E402

JOGO = Path.home() / "Jogos/_teste-limpo"
TPH = Path(__file__).with_name("bala_na_cor.tph")
BALAS = {n: int(c) for n, c in re.findall(r"~(\w+)~ => (\d+)", TPH.read_text(encoding="utf-8").split("uv_bala BEGIN")[1].split("END")[0])}
TIPO = {"itm": 0x3ED, "spl": 0x3EE, "pro": 0x3FD}
NOVAS = (218, 70, 214, 31, 221, 116, 216, 68, 69, 151)
IMUNES = tuple(re.findall(r"~(\w+\.(?:itm|spl))~", TPH.read_text(encoding="utf-8").split("uv_quem IN")[1].split("BEGIN")[0]))
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


def do_jogo(k, n):
    nome, e = n.rsplit(".", 1)
    p = k.ov.get(n.upper())
    return p.read_bytes() if p else k.ler(nome.upper(), TIPO[e]) if (nome.upper(), TIPO[e]) in k.r else None


@pytest.fixture(scope="module")
def tres():
    k = K(JOGO)
    k.ov = {p.name.upper(): p for p in (JOGO / "override").iterdir()}
    todos = [f"{n}.itm" for n in BALAS] + list(IMUNES) + ["1bull03.pro", "1bull04.pro", "1bull06.pro", "bulletex.pro", "bullet.pro", "slng01.itm"]
    antes = {n: b for n in todos if (b := do_jogo(k, n))}
    assert len(antes) >= 30
    # as que ja tem a cor certa e nenhum tiro 17 a trocar: o .tph nem as regrava
    certas = [f"{n}.itm" for n, c in BALAS.items() if (b := antes.get(f"{n}.itm")) and [struct.unpack_from("<HBBii", e) for e in efeitos(b) if e[:2] == b"\x07\0"] == [(7, 1, 0, c, 16)]
              and (c == 27 or all(struct.unpack_from("<H", b, h + 0x2A)[0] != 17 for h in habs(b)))]
    sai = [n for n in antes if n not in ("bullet.pro", "slng01.itm", *certas)] + [f"uvbl{c}.pro" for c in NOVAS] + ["projectl.ids"]
    um, dois = ({n: b[0] for n, b in rc.consertar(JOGO, TPH, (), vezes=v, outros=sai).items()} for v in (1, 2))
    assert {"bull01.itm", "bull02.itm", "bull06.itm"} <= set(certas)
    return antes, {**{n: antes[n] for n in certas}, **um}, {**{n: antes[n] for n in certas}, **dois}


def habs(b):
    o, n = struct.unpack_from("<I", b, 0x64)[0], struct.unpack_from("<H", b, 0x68)[0]
    return [o + 0x38 * i for i in range(n)]


def efeitos(b):
    return [b[o:o + 48] for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48)]


def numero(ids, nome):
    return int(re.search(rf"(?mi)^(\S+)\s+{nome}\b", ids.decode("latin1"))[1], 0) + 1


def test_a_cor_da_mao_e_a_do_ar(tres):
    antes, um, _ = tres
    por = {numero(um["projectl.ids"], f"uvbl{c}"): um[f"uvbl{c}.pro"][0x124] for c in NOVAS} | {305: 218, 306: um["1bull03.pro"][0x124], 307: um["1bull04.pro"][0x124], 308: 31, 309: um["1bull06.pro"][0x124], 17: 27, 18: um["bulletex.pro"][0x124], 20: 27}
    vistas = 0
    for n, cor in BALAS.items():
        if (b := um.get(f"{n}.itm")) is None:
            continue
        vistas += 1
        assert [struct.unpack_from("<HBBii", e) for e in efeitos(b) if e[:2] == b"\x07\0"] == [(7, 1, 0, cor, 16)] and [e[12] for e in efeitos(b) if e[:2] == b"\x07\0"] == [2], n
        assert {por[struct.unpack_from("<H", b, h + 0x2A)[0]] for h in habs(b) if b[h] == 2} <= {cor}, n
    assert vistas >= 24


def test_so_isso_muda(tres):
    antes, um, dois = tres
    assert um == dois
    for n in (f"{x}.itm" for x in BALAS):
        if n not in um:
            continue
        a, z = antes[n], um[n]
        assert len(habs(a)) == len(habs(z)) and [e for e in efeitos(a) if e[:2] != b"\x07\0"] == [e for e in efeitos(z) if e[:2] != b"\x07\0"], n
        for x, y in zip(habs(a), habs(z)):
            assert a[x:x + 0x20] + a[x + 0x22:x + 0x2A] + a[x + 0x2C:x + 0x38] == z[y:y + 0x20] + z[y + 0x22:y + 0x2A] + z[y + 0x2C:y + 0x38], n
        assert a[:0x64] == z[:0x64], n
    for c in NOVAS:
        assert um[f"uvbl{c}.pro"] == antes["bullet.pro"][:0x124] + bytes([c]) + antes["bullet.pro"][0x125:]


def test_quem_barra_a_comum_barra_a_colorida(tres):
    antes, um, _ = tres
    num = [numero(um["projectl.ids"], f"uvbl{c}") - 1 for c in NOVAS]
    achou = 0
    for n in IMUNES:
        if n not in um:
            continue
        tem = lambda b, p: sorted(e[:4] + e[8:] for e in efeitos(b) if struct.unpack_from("<H", e)[0] in (83, 197) and struct.unpack_from("<i", e, 8)[0] == p)  # noqa: E731
        sem = lambda x: [e[:4] + e[8:] if False else e[:4] + e[12:] for e in x]  # noqa: E731
        base = sorted(sem([e for e in efeitos(antes[n]) if struct.unpack_from("<H", e)[0] in (83, 197) and struct.unpack_from("<i", e, 8)[0] == 16]))
        achou += len(base)
        assert base, n
        for p in num:
            assert sorted(sem([e for e in efeitos(um[n]) if struct.unpack_from("<H", e)[0] in (83, 197) and struct.unpack_from("<i", e, 8)[0] == p])) == base, (n, p)
        assert all(tem(um[n], p) == tem(antes[n], p) for p in (16, 17, 19, 304, 305, 306, 307, 308)), n
    assert achou >= 5


@pytest.mark.parametrize("jogo", [JOGO, Path.home() / "Jogos/_prova-1980"], ids=lambda x: x.name)
def test_a_lista_de_quem_barra_a_bala_esta_inteira(jogo):
    if not (jogo / "chitin.key").exists():
        pytest.skip("copia apagada")
    k = K(jogo)
    k.ov = {p.name.upper(): p for p in (jogo / "override").iterdir()}
    achados = set()
    for e in ("itm", "spl"):
        for n in {n for n, t in k.r if t == TIPO[e]} | {n[:-4] for n in k.ov if n.endswith("." + e.upper())}:
            b = do_jogo(k, f"{n.lower()}.{e}")
            if len(b) > 0x71 and any(struct.unpack_from("<H", x)[0] in (83, 197) and struct.unpack_from("<i", x, 8)[0] == 16 for x in efeitos(b)):
                achados.add(f"{n.lower()}.{e}")
    assert achados == set(IMUNES)
