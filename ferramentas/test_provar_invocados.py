"""provar_invocados.py sem jogo: a regra aceita a cena certa e acusa cada coisa que a partida ja pegou (29/12/2026)."""
import struct
from pathlib import Path

import pytest

import provar_invocados as p
from lojas_itens import Leitor


def ficha(perdeu=0, lado=255, efeitos=(), itens=()):
    b = bytearray(0x2D4)
    b[:8] = b"CRE V1.0"
    struct.pack_into("<H", b, 0x24, p.VIDA - perdeu)
    b[0x270] = lado
    struct.pack_into("<II", b, 0x2C4, len(b), len(efeitos))
    for op, res in efeitos:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        e[0x8C:0x8C + len(res)] = res
        b += e
    struct.pack_into("<II", b, 0x2BC, len(b), len(itens))
    for i in itens:
        b += i.ljust(20, b"\0")
    return bytes(b)


PRESO = ((126, b""), (278, b""), (0, b""))


def cena():
    andou = {n: (p.CHAO - x, 0, ficha()) for n, x in {"uvqv0": 181, "uvqv1": 408, "uvqt1": 208, "uvqv2": 408}.items()}
    luta = {n: (0, 0, ficha()) for n in (*p.APANHA, *p.LUTA)} | {n: (0, 0, ficha(x)) for n, x in {"uvqe1": 300, "uvqe2": 110, "uvqe3": 110, "uvqf": p.VIDA, "uvqz2": 180}.items()}
    luta["uvqk1"] = (0, 0, ficha(150, efeitos=PRESO))
    acabou = luta | {n: (0, 0, ficha(x)) for n, x in {"uvqd1": 65, "uvqd2": p.VIDA, "uvqd3": 60}.items()}
    novo = ((206, b"UVREDDS"),)
    outros = [ficha(lado=4, itens=(b"UVARGOL",)), ficha(lado=4, itens=(b"UVAGGOL",)), ficha(lado=4, itens=(b"DW#DJINN",), efeitos=novo), ficha(itens=(b"B1-20M4",)), ficha(itens=(b"B1-20M4",)), ficha(itens=(b"DW#DJINN",)), ficha(lado=128)]
    return [(andou, []), (luta, []), (acabou, []), (dict(acabou), outros)]


def test_a_cena_certa_passa():
    assert all(ok is True for ok, _ in p.julgar(cena()))


@pytest.mark.parametrize("save, quem, nova", [
    (0, "uvqv1", (p.CHAO - 208, 0, ficha())), (1, "uvqe2", (0, 0, ficha(290))), (1, "uvqz2", (0, 0, ficha(20))), (1, "uvqe4", (0, 0, ficha(5))), (1, "uvqg", (0, 0, ficha(74))), (1, "uvqn", (0, 0, ficha(9))), (1, "uvqk2", (0, 0, ficha(8))),
    (1, "uvqa1", (0, 0, ficha(84))), (1, "uvqf", (0, 0, ficha(40))), (1, "uvqz1", (0, 0, ficha(39))), (1, "uvqk1", (0, 0, ficha(56))), (2, "uvqd1", (0, 0, ficha())), (3, "uvqd1", (0, 0, ficha(90))),
    (2, "uvqd2", (0, 0, ficha(50))), (2, "uvqd3", (0, 0, ficha(p.VIDA))), (2, "uvqd4", (0, 0, ficha(7)))])
def test_cada_defeito_reprova(save, quem, nova):
    s = cena()
    s[save][0][quem] = nova
    assert any(ok is False for ok, _ in p.julgar(s))


def test_inimigo_com_o_novo_reprova_e_quem_sumiu_e_sem_prova():
    s = cena()
    s[3][1][3] = ficha(itens=(b"UVARGOL",))
    assert any(ok is False for ok, _ in p.julgar(s))
    s = cena()
    del s[1][0]["uvqe1"]
    assert any(ok is None for ok, _ in p.julgar(s))


def test_as_cobaias_usam_uma_arma_que_existe():
    """29/12/2026: a arma saiu com outro nome, a cobaia bateu de punho e a prova reprovou o componente certo"""
    copia = Path.home() / "Jogos/_prova-virtude"
    if not (copia / "chitin.key").exists():
        pytest.skip("precisa do jogo")
    l = Leitor(copia)

    class Falso:
        def ler(self, n, ext):
            return l.ler({"uvargol": "b1-20m4", "uvaggol": "b1-20m4", "uvdjin1": "djinnisu"}.get(n, "elairsu2" if n.startswith(("uvair", "uvagu")) else n), ext).replace(b"B1-20M4\0", b"UVARGOL\0").replace(b"b1-20m4\0", b"UVARGOL\0")
    arq = p.montar(Falso(), l.ler("ogre01", "cre"))
    assert {arma + ".itm" for _, arma, *_ in p.LUTA.values() if arma} == {n for n in arq if n.endswith(".itm")}


def test_area_da_prova_sem_bicho_sorteado():
    """01/01/2027: o roteiro da area punha lobos na cena; some o roteiro, libera o salvar e nada mais muda"""
    original = bytearray(range(256)) * 2
    original[0x14] = 0xFF
    original[0x94:0x9C] = b"BG5600\0\0"
    nova = p.area_da_prova(type("L", (), {"ler": lambda self, n, e: bytes(original)})())
    assert nova[0x94:0x9C] == bytes(8) and nova[0x14] == 0xFE
    assert [i for i, (a, b) in enumerate(zip(original, nova)) if a != b] == [0x14, *range(0x94, 0x9A)]


def test_nenhuma_prova_le_a_area_crua():
    cruas = [x.name for x in Path(p.__file__).parent.glob("provar_*.py") if x.name != "provar_invocados.py" and 'ler("bg5600", "are")' in x.read_text()]
    assert not cruas
