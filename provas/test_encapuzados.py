import struct

import encapuzados as e


def ef(op, res="", p1=0):
    return struct.pack("<HBBiiBBIBB8s", op, 2, 0, p1, 0, 0, 0, 0, 100, 0, res.encode()) + bytes(20)


def item(golpe=(), ativo=(), passivo=(), cat=20, larga=4):
    h1, h3 = bytearray(56), bytearray(56)
    h1[0], h3[0] = 1, 3
    struct.pack_into("<HH", h1, 0x1E, len(golpe), len(passivo))
    struct.pack_into("<HH", h3, 0x1E, len(ativo), len(passivo) + len(golpe))
    b = bytearray(0x72)
    struct.pack_into("<IH", b, 0x18, larga, cat)
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 2, 0x72 + 112, 0, len(passivo))
    return bytes(b) + bytes(h1) + bytes(h3) + b"".join([*passivo, *golpe, *ativo])


def magia(tipo, formas):
    """formas = [(nivel minimo, [efeitos])]"""
    b = bytearray(0x72)
    struct.pack_into("<H", b, 0x1C, tipo)
    struct.pack_into("<IHIHH", b, 0x64, 0x72, len(formas), 0x72 + 40 * len(formas), 0, 1)
    hs, es = b"", [ef(50)]
    for n, xs in formas:
        h = bytearray(40)
        struct.pack_into("<H", h, 0x10, n)
        struct.pack_into("<HH", h, 0x1E, len(xs), len(es))
        hs, es = hs + bytes(h), es + xs
    return bytes(b) + hs + b"".join(es)


MAGIAS = {"spwi304": magia(1, [(1, [ef(12, p1=1)]), (10, [ef(321, "spwi304"), ef(12, p1=10)]), (20, [ef(12, p1=20)])]), "sppr101": magia(2, [(1, [ef(12)])])}


def ler(itens):
    return lambda n, t: (itens if t == "itm" else MAGIAS).get(n.lower(), b"")


def test_golpe_e_passivo_entram_poder_ativado_so_da_lista():
    solta = ef(146, "SPWI304", 7)
    v = lambda b, n="x": e.trocas(b, n, ler({}))
    assert [(m, n) for _, m, n in v(item(golpe=[solta]))] == [("spwi304", 7)]
    assert [m for _, m, _ in v(item(passivo=[ef(232, "SPWI304")]))] == ["spwi304"]
    assert v(item(ativo=[solta])) == [] and [n for *_, n in v(item(ativo=[solta]), "ring28")] == [1]
    assert v(item(golpe=[solta], cat=11)) == [] and v(item(golpe=[solta], larga=0)) == []
    assert v(item(golpe=[ef(146, "SPPR101")])) == [] and v(item(golpe=[ef(12)])) == []


def test_a_copia_e_inata_tem_so_a_forma_do_nivel_e_vale_para_si_mesma():
    b = e.copia(MAGIAS["spwi304"], "spwi304", "uvmenc00", 10)
    assert e.tipo(b) == e.INATA
    oh, nh, fo, g, gn = struct.unpack_from("<IHIHH", b, 0x64)
    n, j = struct.unpack_from("<HH", b, oh + 0x1E)
    assert (nh, gn, n, j) == (1, 1, 3, 1) and struct.unpack_from("<H", b, oh + 0x10)[0] == 1
    es = [b[z:z + 48] for z in range(fo, len(b), 48)]
    assert [struct.unpack_from("<H", x)[0] for x in es] == [50, 321, 321, 12] and struct.unpack_from("<i", es[3], 4)[0] == 10
    assert [e.nome(x[20:28]) for x in es[1:3]] == ["spwi304", "uvmenc00"]


def test_montar_troca_so_o_nome_da_magia_e_reusa_a_copia():
    itens = {"a": item(golpe=[ef(146, "SPWI304", 10), ef(12)]), "b": item(golpe=[ef(146, "SPWI304", 10)]), "c": item(golpe=[ef(12)])}
    out = e.montar(itens, ler(itens), lambda n: False)
    assert sorted(out) == ["a.itm", "b.itm", "uvmenc00.spl"] and len(out["a.itm"]) == len(itens["a"])
    dif = [i for i, (x, y) in enumerate(zip(out["a.itm"], itens["a"])) if x != y]
    assert max(dif) - min(dif) < 8
    MAGIAS["uvmenc00"] = out["uvmenc00.spl"]
    assert e.montar(["a"], ler({"a": out["a.itm"]}), lambda n: False) == {}  # duas vezes da no mesmo


def test_a_copia_guarda_o_nome_e_a_descricao_da_magia():
    b = bytearray(MAGIAS["spwi304"])
    struct.pack_into("<I", b, 0x08, 12093)
    struct.pack_into("<I", b, 0x50, 9797)
    z = e.copia(bytes(b), "spwi304", "uvmenc00", 10)
    assert struct.unpack_from("<I", z, 0x08)[0] == 12093 and struct.unpack_from("<I", z, 0x50)[0] == 9797
    dif = [i for i in range(0x64) if z[i] != b[i]]
    assert dif == [0x1C]  # no cabecalho, so o tipo


def test_item_que_nao_existe_ou_vazio_e_ignorado():
    assert e.montar(["sumiu", "a"], ler({"a": item(golpe=[ef(146, "NAOHA")])}), lambda n: False) == {}


def test_a_copia_de_magia_sem_nome_fica_sem_nome():
    """26/12: a EET achou a UVMENC23 com nome 0, que na tela vira '<NO TEXT>'."""
    b = bytearray(MAGIAS["spwi304"])
    struct.pack_into("<I", b, 8, 0)
    assert struct.unpack_from("<i", e.copia(bytes(b), "spwi304", "uvmenc00", 10), 8)[0] == -1
