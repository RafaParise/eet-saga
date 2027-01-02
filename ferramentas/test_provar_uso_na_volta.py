"""python3 -m pytest -q test_provar_uso_na_volta.py"""
import struct

import pytest

import provar_uso_na_volta as p

COND = {0: "CLASS=n", 1: "STAT(KIT)=n", 2: "UVNIVEL>n", 3: "RACE=n"}


def magia(*efs, habilidades=1):
    """efs = (op, p1, p2, tempo, recurso)"""
    b = bytearray(0x72)
    struct.pack_into("<H", b, 0x68, habilidades)
    struct.pack_into("<I", b, 0x6A, 0x72)
    for op, p1, p2, t, r in efs:
        e = bytearray(48)
        struct.pack_into("<HBBii", e, 0, op, 2, 0, p1, p2)
        e[12] = t
        e[20:28] = r.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


def ficha(nome="X", nivel=2, vida=20, poderes=(), classe=12, kit=p.SEM_KIT):
    b = bytearray(0x2D4)
    b[:8] = b"CRE V1.0"
    struct.pack_into("<HH", b, 0x24, vida, vida)
    b[0x234:0x237], b[0x273] = bytes((nivel, 1, 1)), classe
    struct.pack_into("<I", b, 0x244, kit)
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    struct.pack_into("<II", b, 0x2B0, len(b), len(poderes))
    for s in poderes:
        b += s.encode().ljust(8, b"\0") + bytes(4)
    return bytes(b)


PORTA = {"da": magia((171, 0, 0, 1, "poder")), "porta": magia((326, 12, 0, 1, "da")), "vida": magia((326, 12, 0, 1, "maisum")), "maisum": magia((18, 1, 0, 9, "")),
         "so_kit": magia((326, 0x4000, 1, 1, "da")), "uvua001": magia((326, 0, 2, 1, "uvud001")), "uvud001": magia((326, 0, 2, 1, "porta"), (206, 0, 0, 9, "uvud001"))}


def le(n):
    return PORTA.get(n.lower(), b"")


CELULAS = [(1, "porta"), (5, "porta"), (1, "vida"), (2, "vida"), (3, "vida"), (1, "nada")]


def conta(f, nivel):
    return p.da_tabela(le, COND, CELULAS, f, nivel)


def test_a_conta_para_no_nivel_e_segue_a_classe():
    assert conta(ficha(), 2) == {"PODER": 1, "VIDA": 2}
    assert conta(ficha(), 5) == {"PODER": 2, "VIDA": 3}
    assert conta(ficha(classe=1), 5) == {"VIDA": 0}


def test_com_o_2970_a_conta_e_a_mesma():
    assert p.da_tabela(le, COND, [(1, "uvua001")], ficha(), 2) == p.da_tabela(le, COND, [(1, "porta")], ficha(), 2)


def test_poder_de_nivel_futuro_conta_zero():
    assert p.da_tabela(le, COND, [(9, "porta")], ficha(), 2)["PODER"] == 0


def test_kit_com_as_metades_trocadas():
    assert p.kit(ficha()) == 0x4000
    assert p.da_tabela(le, COND, [(1, "so_kit")], ficha(), 1)["PODER"] == 1
    assert "PODER" not in p.da_tabela(le, COND, [(1, "so_kit")], ficha(kit=0x800000), 1)


def test_condicao_desconhecida_para_a_prova():
    with pytest.raises(ValueError):
        p.vale("RACE=n", 1, ficha(), 1)
    with pytest.raises(ValueError):
        p.aplica(lambda n: magia((171, 0, 0, 1, "poder"), habilidades=2), COND, "x", ficha(), 1, p.collections.Counter())


def fotos(**troca):
    boas = {1: ficha(vida=22, poderes=["PODER"]), 3: ficha(vida=22, poderes=["PODER"]), 4: ficha(nivel=5, vida=60, poderes=["PODER"] * 2), 6: ficha(nivel=5, vida=60, poderes=["PODER"] * 2)}
    return {**boas, **{int(k[1:]): f for k, f in troca.items()}}


def test_certo_passa():
    assert p.conferir("X", ficha(), fotos(), conta) == ([], [])


def test_dobro_ja_na_entrada():
    ruim, _ = p.conferir("X", ficha(), fotos(p1=ficha(vida=22, poderes=["PODER"] * 2)), conta)
    assert any("entrou" in z and "2 uso(s), a tabela da 1" in z for z in ruim)


def test_soma_na_volta_e_depois_da_recarga():
    assert any("voltou, nivel" in z for z in p.conferir("X", ficha(), fotos(p3=ficha(vida=22, poderes=["PODER"] * 2)), conta)[0])
    assert any("recarga" in z and "3 uso(s)" in z for z in p.conferir("X", ficha(), fotos(p6=ficha(nivel=5, vida=60, poderes=["PODER"] * 3)), conta)[0])


def test_uso_que_falta_tambem_reprova():
    assert p.conferir("X", ficha(), fotos(p4=ficha(nivel=5, vida=60, poderes=["PODER"]), p6=ficha(nivel=5, vida=60, poderes=["PODER"])), conta)[0]


def test_vida_da_entrada_e_da_volta():
    assert any("vida maxima 20 -> 24, a tabela soma 2" in z for z in p.conferir("X", ficha(), fotos(p1=ficha(vida=24, poderes=["PODER"]), p3=ficha(vida=24, poderes=["PODER"])), conta)[0])
    assert any("voltou: vida max 22 -> 24" in z for z in p.conferir("X", ficha(), fotos(p3=ficha(vida=24, poderes=["PODER"])), conta)[0])


def cenario():
    todos = {n: ficha(n) for n in p.QUEM}
    sobe = {n: ficha(n, nivel=9) for n in p.QUEM}
    return ["recarregou 5 0"], dict.fromkeys(p.PARADAS, "save"), {1: todos, 2: {}, 3: todos, 4: sobe, 5: {}, 6: sobe}


def test_partida_inteira_e_prova():
    assert p.sem_prova(*cenario()) == ""


@pytest.mark.parametrize("estraga, diz", [
    (lambda li, s, e: s.pop(4), "faltam os saves: subiu"), (lambda li, s, e: li.clear(), "recarga"), (lambda li, s, e: li.__setitem__(0, "recarregou 5 1"), "recarga"),
    (lambda li, s, e: e.__setitem__(2, e[1]), "ainda esta"), (lambda li, s, e: e.__setitem__(3, {}), "nao esta"), (lambda li, s, e: e.__setitem__(4, e[3]), "nao subiu"),
    (lambda li, s, e: e[3].__setitem__("UVNVC2", ficha("UVNVC2", vida=0)), "entrou: UVNVC2 sem vida")])
def test_partida_pela_metade_nao_e_prova(estraga, diz):
    c = cenario()
    estraga(*c)
    assert diz in p.sem_prova(*c)


def test_molde():
    b = p.molde(ficha("EDWIN", classe=1, kit=0x800000), "UVNVM9", 9, 135001)
    x = p.c.ler_cre(b)
    assert (x["interno"], x["niveis"][0], x["xp"], p.kit(b)) == ("UVNVM9", 9, 135001, 0x4000)


def test_outro_nome_guarda_o_resto_da_ficha():
    b = ficha("KIVAN", kit=0x4000, poderes=["PODER"])
    n = p.outro_nome(b, "UVNVK2")
    assert len(n) == len(b) and n[:0x280] == b[:0x280] and n[0x2A0:0x2CC] == b[0x2A0:0x2CC] and n[0x2D4:] == b[0x2D4:]
    assert p.c.ler_cre(n)["interno"] == "UVNVK2" and not any(n[0x2CC:0x2D4])


@pytest.mark.parametrize("estado, vida, e", [(0, 20, False), (0x80, 10, True), (0x800, 10, True), (0, 0, True), (0x10, 20, False)])
def test_de_pedra_ou_sem_vida_e_caido(estado, vida, e):
    b = bytearray(ficha(vida=vida))
    struct.pack_into("<I", b, 0x20, estado)
    assert p.caido(bytes(b)) is e


def test_ninguem_usa_o_nome_de_quem_ja_esta_no_mundo():
    assert all(n.startswith("UVNV") for n in p.QUEM)


def test_global_do_save():
    g = bytearray(0xB4) + b"UVPARADA".ljust(32, b"\0") + bytes(8) + struct.pack("<i", 5) + bytes(40)
    struct.pack_into("<II", g, 0x38, 0xB4, 1)
    assert p.global_de(bytes(g), "UVPARADA") == 5 and p.global_de(bytes(g), "OUTRA") is None
