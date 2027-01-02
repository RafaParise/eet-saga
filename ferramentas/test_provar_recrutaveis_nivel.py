import struct
from pathlib import Path

import auditar_progressao as a
import provar_recrutaveis_nivel as n
import pytest
from lojas_itens import Leitor

JOGO = next((p for p in (Path.home() / "Jogos/_prova-e", Path.home() / "Jogos/_prova-iwd2ui") if (p / "chitin.key").is_file()), None)
pytestmark = pytest.mark.skipif(not JOGO, reason="sem a copia do jogo")


@pytest.fixture(scope="module")
def l():
    return Leitor(JOGO)


@pytest.fixture(scope="module")
def x():
    return a.Auditoria(JOGO)


@pytest.fixture(scope="module")
def todos(l, x):
    return {q.nome: q for q in n.casos(l, x)}


def subida(l, x, q, parada):
    """a ficha da entrada e a mesma depois, com tudo o que as tabelas mandam"""
    f0 = bytearray(l.ler(q.arq, "cre"))
    f = bytearray(f0)
    xp = n.alvos(x, q, f0)[parada]
    struct.pack_into("<I", f, 0x18, xp)
    de = tuple(f0[0x234:0x234 + len(q.partes)])
    nv = n.niveis(x, q, xp, de)
    f[0x234:0x234 + len(nv)] = bytes(nv)
    f[0x52], s = n.numeros(x, q, nv)
    f[0x54:0x59] = bytes(z & 255 for z in s)
    struct.pack_into("<H", f, 0x26, struct.unpack_from("<H", f0, 0x26)[0] + n.vida(x, q, de, nv)[0])
    return bytes(f0), f


def test_ninguem_some_calado(l, x, todos):
    nomes = {q for q, arq, _, _ in n.m.fichas(l) if not any(n.re.fullmatch(r, arq) for r, _ in n.m.EXCECOES)}
    assert set(todos) | set(n.sem_ficha(l, x)) == nomes and not set(todos) & set(n.sem_ficha(l, x))


def test_cadaver_e_urso_nao_sobem(todos):
    assert todos["aerie"].arq != "aerbod01" and todos["cernd"].partes == ["DRUID"]


def test_petrificada_entra_e_e_curada(l, x, todos):
    linhas = " ".join(y for _, y in n.fases(x, l, [todos["branwen"], todos["kagain"]]))
    assert linhas.count("STONE_TO_FLESH") == 1 and 'Player1,ReallyForceSpell("branwen"' in linhas


def test_dupla_so_sobe_a_classe_nova(l, x, todos):
    q = todos["anomen"]
    f = l.ler(q.arq, "cre")
    assert q.largada == "FIGHTER" and n.niveis(x, q, 2_700_001, tuple(f[0x234:0x237])) == (7, 20)
    assert n.valendo(q, (7, 7)) == [("CLERIC", 7)] and len(n.valendo(q, (7, 8))) == 2


def test_multiclasse_divide_o_xp_e_as_paradas_sobem(l, x, todos):
    assert n.niveis(x, todos["jaheira"], 1_000_002, (1, 1, 1))[0] == n.g.nivel_de(x, "FIGHTER", 500_001)
    for q in todos.values():
        v = n.alvos(x, q, l.ler(q.arq, "cre"))
        assert v == sorted(v) and v[-1] > v[0]


def test_acusa_cada_perda(l, x, todos):
    q = todos["kagain"]  # guerreiro puro: sem magia e sem poder de tabela para atrapalhar a conta
    f0, f = subida(l, x, q, 0)
    assert n.conferir(x, q, f0, bytes(f)) == []

    def com(muda):
        z = bytearray(f)
        muda(z)
        return " ".join(n.conferir(x, q, f0, bytes(z)))
    assert "raca mudou" in com(lambda z: z.__setitem__(0x272, 1))
    assert "THAC0" in com(lambda z: z.__setitem__(0x52, 3))
    assert "salvaguardas" in com(lambda z: z.__setitem__(0x54, 1))
    assert "niveis" in com(lambda z: z.__setitem__(0x234, 9))
    assert "vida +" in com(lambda z: struct.pack_into("<H", z, 0x26, 200))
    ef = struct.unpack_from("<I", f, 0x2C4)[0]
    vez = next(i for i in range(99) if struct.unpack_from("<I", f, ef + 264 * i + 8)[0] == 233)
    assert "caiu" in com(lambda z: struct.pack_into("<I", z, ef + 264 * vez + 0x14, 0))
    assert "estrelas" in com(lambda z: struct.pack_into("<I", z, ef + 264 * vez + 0x14, 7))
    o = struct.unpack_from("<I", f, 0x2BC)[0]
    assert "perdeu item" in com(lambda z: z.__setitem__(slice(o, o + 8), b"OUTRO\0\0\0"))


def test_segunda_leva_cobre_o_que_a_primeira_nao_viu(l, x, todos):
    outra = n.casos(l, x, segunda=True)
    assert not {q.arq for q in outra} & {q.arq for q in todos.values()}
    assert any(q.nome == "imoen2" and q.largada == "THIEF" for q in outra)
    grupos = n.repartir(outra)
    assert sum(map(len, grupos)) == len(outra) and all(len({q.nome for q in z}) == len(z) <= 5 for z in grupos)


def test_xp_com_desconto_de_sub_raca():
    assert n.desconto({"efeitos": {(104, 90, "SR_VCBA"): 1, (37, 1, "SR_VCBA"): 1}}) == {"SR_VCBA": 90}
    assert n.desconto({"efeitos": {}}) == {}


def test_conferir_roda_em_todas_as_fichas_sem_quebrar(l, x, todos):
    for q in [*todos.values(), *n.casos(l, x, segunda=True)]:
        f0, f = subida(l, x, q, 3)
        assert not [e for e in n.conferir(x, q, f0, bytes(f)) if "niveis" in e], q.arq


def test_bonus_de_raca_nas_salvaguardas_para_em_zero(l, x, todos):
    q = todos["kagain"]  # anao: -5 em tres delas
    f0, f = subida(l, x, q, 3)
    bonus = [w - v for w, v in zip(f0[0x54:0x59], n.numeros(x, q, tuple(f0[0x234:0x235]))[1])]
    assert min(bonus) == -5
    z = bytearray(f)
    z[0x54:0x59] = bytes(max(0, y + b) for y, b in zip(f[0x54:0x59], bonus))
    assert 0 in z[0x54:0x59] and n.conferir(x, q, f0, bytes(z)) == []
    z[0x54] += 1
    assert "salvaguardas" in " ".join(n.conferir(x, q, f0, bytes(z)))


def test_reforco_do_monge_so_pode_sumir_do_nivel_12_em_diante(l, x, todos, monkeypatch):
    q = todos["rasaad"]
    ficha = lambda nv, ef: {"xp": n.g.limiar(x, "MONK", nv) + 1, "niveis": (nv, 0, 0), "vida max": 20, "sabe": n.collections.Counter(), "memo": n.collections.Counter(),  # noqa: E731
                            "efeitos": n.collections.Counter(ef)}
    for nivel, acusa in ((11, True), (12, False)):
        lidas = iter([ficha(1, {(278, 2, "UVMOIN"): 1}), ficha(nivel, {})])
        monkeypatch.setattr(n.c, "ler_cre", lambda _: next(lidas))  # noqa: B023
        monkeypatch.setattr(n, "pericias", lambda *_: [])
        f = bytes(l.ler(q.arq, "cre"))
        assert any("perdeu efeito" in e for e in n.conferir(x, q, f, f)) is acusa, nivel


def magia(*efs):
    """SPL so com efeitos (opcode, p1, p2, recurso)"""
    b = bytearray(0x72)
    struct.pack_into("<I", b, 0x6A, 0x72)
    for op, p1, p2, rec in efs:
        e = bytearray(48)
        struct.pack_into("<H", e, 0, op)
        struct.pack_into("<II", e, 4, p1, p2)
        e[20:28] = rec.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


class Falso:
    """o jogo com so estas magias"""
    def __init__(self, **m):
        self.m, self.k = m, self

    def tab(self, _):
        return type("Tabela", (), {"lin": [("0_NONE", []), ("1_UVNIVEL>n", [])]})

    def tem(self, s, _):
        return s in self.m

    def pega(self, s, _):
        return self.m[s]


def test_corrente_segue_so_a_classe_e_o_kit_da_pessoa():
    jogo = Falso(CEL=magia((326, 2, 105, "GUE"), (326, 4, 105, "LAD"), (326, 0x80000000, 109, "DESV"), (326, 7, 122, "ESCOLHA"), (321, 0, 0, "GUE")),
                 GUE=magia((326, 0, 0, "FUNDO")), FUNDO=magia((171, 0, 0, "PODER")), LAD=magia(), DESV=magia(), ESCOLHA=magia())
    f = bytearray(0x300)
    f[0x273] = 2
    assert n.corrente(jogo, "CEL", f) == [("CEL", True), ("GUE", True), ("FUNDO", True), ("ESCOLHA", False)]
    f[0x273] = 1
    struct.pack_into("<HH", f, 0x244, 0x8000, 0)
    assert n.corrente(jogo, "CEL", f) == [("CEL", True), ("DESV", True), ("ESCOLHA", False)]
    jogo.m["GUE"] = magia((326, 0, 0, "CEL"))  # roda em circulo: para
    f[0x273] = 2
    assert len(n.corrente(jogo, "CEL", f)) < 30


def test_corrente_atravessa_a_guarda_do_2970():
    jogo = Falso(UVUA001=magia((326, 0, 1, "UVUD001")), UVUD001=magia((326, 0, 1, "CEL"), (206, 0, 0, "UVUD001")), CEL=magia((171, 0, 0, "PODER")), DEPOIS=magia((326, 9, 1, "CEL")))
    assert n.corrente(jogo, "UVUA001", bytes(0x300)) == [("UVUA001", True), ("UVUD001", True), ("CEL", True)]
    assert n.corrente(jogo, "DEPOIS", bytes(0x300))[-1] == ("CEL", False)  # so de um nivel em diante
