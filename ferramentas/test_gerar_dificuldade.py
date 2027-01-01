"""P181: as regras do gerador sem jogo: faixas, vida, inchada, sombra e desvio"""
import struct

import pytest

import gerar_dificuldade as g

E = g.Efeito.novo


def spl(*habs, globais=()):
    a = g.Arquivo.__new__(g.Arquivo)
    a.item, a.passo, a.cab, a.globais = False, 40, bytearray(g.CABECA), list(globais)
    a.habs = [(bytearray(struct.pack("<BBHQBBHHHHHHHHHHHHH", 1, 0, 2, 0, 1, 0, 100, nivel, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 42)), list(es)) for nivel, es in habs]
    return a


def test_arquivo_vai_e_volta_igual():
    b = spl((1, [E(39, res="X")]), (5, [E(12), E(142, 3)]), globais=[E(141)]).bytes()
    assert g.Arquivo(b).bytes() == b
    a = g.Arquivo(b)
    assert [[e.op for e in es] for _, es in a.habs] == [[39], [12, 142]] and [e.op for e in a.globais] == [141]


# o motor: nivel zero nao sobe; quem sobe ganha 12; a marca vem da ficha, antes da dificuldade
def inchada(original, agora, marcado=True):
    m = min(original // 12, 3) if marcado else None
    linhas, tudo, _ = g.tabela(0, [201, 202, 203, 204])
    v = {}
    for i, l in enumerate(linhas):
        _, st, a, r = l.split()
        a, r = int(a), int(r)
        v[i] = {"0x112": lambda: m is None or [201, 202, 203, 204][m] != a, "34": lambda: agora < a, "0x103": lambda: v[a] or v[r], "0x104": lambda: not (v[a] or v.get(r, False))}[st]()
    return v[tudo]


@pytest.mark.parametrize("n", range(0, 48))
def test_inchada_so_na_dificuldade_maxima_em_qualquer_nivel(n):
    assert not inchada(n, n)
    assert inchada(n, n + 12) == (n > 0) or n == 0
    assert not inchada(n, n + 12, marcado=False)


@pytest.mark.parametrize("de, ate", [(0, 4), (5, 6), (4, 14), (0, 18), (0, 20), (12, 0), (5, 0)])
def test_a_faixa_da_sombra_pega_os_mesmos_niveis(de, ate):
    e = g.subir(E(39, maximo=ate, minimo=de), "A", "B")
    pega = lambda x, n: not (x.maximo and n > x.maximo) and n >= x.minimo  # noqa: E731  CGameEffect::CheckAdd
    for n in range(1, 41):
        assert pega(e, n + 12) == pega(E(39, maximo=ate, minimo=de), n), n


@pytest.mark.parametrize("limite", [20, 30, 60, 90])
def test_a_vida_da_sombra_pega_as_mesmas(limite):
    assert all((3 * v + 80 >= g.vida(limite)) == (v >= limite) for v in range(1, 200))


def test_dado_do_dano_nao_e_faixa_e_citacao_troca_de_nome():
    e = g.subir(E(12, maximo=10, minimo=6), "A", "B")
    assert (e.maximo, e.minimo) == (10, 6)
    assert g.subir(E(206, res="A"), "A", "B").res == "B" and g.subir(E(206, res="C"), "A", "B").res == "C"
    e = g.subir(E(324, 60, 144, "A"), "A", "B")
    assert (e.p1, e.res) == (260, "B")


def test_dormir_o_original_chama_a_sombra_e_para():
    a = spl((1, [E(324, 0, 19, "SPWI116", ate=29), E(39, 0, 1, maximo=4, poder=1), E(141, alvo=1)]))
    s = g.fazer_sombra(a, "SPWI116", "UVD000")["UVD000"]
    assert [(e.op, e.maximo, e.res) for e in s.habs[0][1]] == [(324, 0, "UVD000"), (39, 16, "")]  # o que cai em quem lanca fica so no original
    es = g.desviar(a, "SPWI116", {0: "UVD000"}, 225).habs[0][1]
    assert [(e.op, e.p2, e.res) for e in es[:2]] == [(326, 225, "UVD000"), (324, 225, "SPWI116")] and es[0].poder == 1 and len(es) == 5


def test_atordoar_divide_a_vida_em_tres_e_as_chances_somam_cem():
    s = g.fazer_sombra(spl((1, [E(324, 90, 144, "P"), E(210)])), "P", "UVD001")
    assert set(s) == {"UVD001", "UVD001A", "UVD001B", "UVD001C"}
    assert [(e.op, e.p1, e.p2) for e in s["UVD001"].habs[0][1]] == [(324, 350, 144), (324, 350, 144), (326, 170, 145), (326, 260, 145), (326, 350, 145)]
    for n, rodadas in (("A", (9, 16)), ("B", (6, 8)), ("C", (4, 4))):  # o dado do motor e viciado para cima; 8 rodadas tem menos de 1 em 200
        es = [e for e in s["UVD001" + n].habs[0][1] if e.op == 45]
        assert (min(e.dura for e in es), max(e.dura for e in es)) == (6 * rodadas[0], 6 * rodadas[1])
        cobre = [sum(e.de <= r <= e.ate for e in es) for r in range(100)]
        assert cobre == [1] * 100  # toda rolagem cai em uma duracao, e so em uma


def test_matar_vira_morte_comum_com_o_mesmo_salvamento():
    es = g.fazer_sombra(spl((1, [E(324, 60, 144, "M"), E(209, salva=4, poder=9)])), "M", "UVD002")["UVD002"].habs[0][1]
    assert (es[-1].op, es[-1].salva, es[-1].poder) == (13, 4, 9) and es[-2].p1 == 260


def test_dissipar_escreve_o_nivel_de_quem_lanca_mais_doze():
    s = g.fazer_sombra(spl((1, [E(58, 0, 1), E(142)])), "D", "UVD003")["UVD003"]
    assert len(s.habs) == g.CONJURADOR
    for h, es in s.habs:
        n, = struct.unpack_from("<H", h, 0x10)
        assert (es[0].p1, es[0].p2) == (n + 12, 2)
    s = g.fazer_sombra(spl((1, [E(58, 20, 2)])), "D", "UVD003")["UVD003"]
    assert len(s.habs) == 1 and s.habs[0][1][0].p1 == 32


def test_arma_so_leva_o_efeito_com_teto():
    s = g.fazer_sombra(spl((1, [E(12), E(55, 4, 3, maximo=5), E(25)])), "W", "UVD004", so_teto=True)["UVD004"]
    assert [(e.op, e.maximo) for e in s.habs[0][1]] == [(55, 17)]


def ficha(nivel, bandeira=0, roteiro=b"X"):
    b = bytearray(0x2D4)
    b[:8], b[0x234], b[0x280:0x280 + len(roteiro)] = b"CRE V1.0", nivel, roteiro
    struct.pack_into("<I", b, 0x10, bandeira)
    return bytes(b)


def test_marca_por_faixa_e_quem_fica_fora():
    assert [g.faixa(ficha(n), set()) for n in (0, 11, 12, 23, 24, 35, 36, 47, 60)] == [0, 0, 1, 1, 2, 2, 3, 3, 3]
    assert g.faixa(ficha(5, 1 << 22), set()) is None and g.faixa(ficha(5, roteiro=b"Imoen"), {"IMOEN"}) is None


@pytest.mark.parametrize("novo", [0, 1])
@pytest.mark.parametrize("ja", [0, 2])
def test_marcar_a_ficha_nao_estraga_o_que_vem_depois(novo, ja):
    tam = 264 if novo else 48
    b = bytearray(ficha(5)) + b"M" * 12 + b"\0" * tam * ja + b"I" * 20 + b"S" * 80  # magias, efeitos, itens, casas
    b[0x33] = novo
    base = 0x2D4
    for s, v in ((0x2A0, base), (0x2A8, base + 12), (0x2B0, base + 12), (0x2BC, base + 12 + tam * ja), (0x2B8, base + 32 + tam * ja)):
        struct.pack_into("<I", b, s, v)
    struct.pack_into("<II", b, 0x2C4, base + 12, ja)
    c = g.marcar(g.marcar(bytes(b), 238), 0, 206, "UVD001")
    at = lambda s, n: c[struct.unpack_from("<I", c, s)[0]:][:n]  # noqa: E731
    assert (at(0x2A0, 12), at(0x2BC, 20), at(0x2B8, 80)) == (b"M" * 12, b"I" * 20, b"S" * 80)
    assert len(c) == len(b) + 2 * tam and g.marcas(c) == [238]
    assert [(e.op, e.res) for e in g.efeitos_ficha(c)][-2:] == [(328, ""), (206, "UVD001")] and struct.unpack_from("<I", c, 0x2C8)[0] == ja + 2


def test_copia_do_norte_herda_a_decisao_do_original():
    assert g.copias_do_norte("  ~uvj058 doves 1560~\n ~uvj001 amaunat~") == {"UVJ058": "DOVES"}
    assert g.copias_do_norte()["UVJ058"] == "DOVES" and "DOVES.itm" in g.decisoes()


def test_marca_de_estado_antes_do_desvio_nao_reprova():
    """leva 20: o 2790 pos o 328 na frente do 326 da Nevoa Mortal; qualquer outro efeito antes do desvio ainda reprova"""
    from types import SimpleNamespace as E

    import gerar_dificuldade as gd
    marca, desvio, dano = E(op=328, p2=158, res=""), E(op=326, p2=225, res="UVD051"), E(op=12, p2=0, res="")
    vale = lambda es, tem=b"x": gd.chama_a_sombra(es, (225, 226), lambda n: tem)  # noqa: E731
    assert vale([desvio, dano]) and vale([marca, desvio, dano])
    assert not vale([dano, desvio]) and not vale([marca, dano, desvio]) and not vale([marca]) and not vale([])
    assert not vale([desvio], b"") and not vale([E(op=326, p2=9, res="UVD051")])
