"""Testes do objetos_das_biografias.py (P379 e P380): cada falta que ele promete achar, provada com um caso errado."""
import copy
import struct

import objetos_das_biografias as o


def test_os_seis_textos_estao_inteiros():
    assert list(o.faltas(*o.ler())) == []


def achou(muda, trecho):
    dados = copy.deepcopy(o.ler())
    muda(*dados)
    r = list(o.faltas(*dados))
    assert any(trecho in x for x in r), r


def test_cada_falta_e_vista():
    achou(lambda t, ob, c, s, i: t.update(OBBLADE=t["OBBLADE"] + " Levava um astrolabio."), "palavra que ninguem leu: 'astrolabio'")
    achou(lambda t, ob, c, s, i: t.update(OBBLADE=t["OBBLADE"] + " Outra flauta."), "objeto sem decisao: 'flauta'")
    achou(lambda t, ob, c, s, i: ob["fichas"]["OCTOTEMI"].pop(0), "item sem trecho nas biografias: cachimbo_elowen")
    achou(lambda t, ob, c, s, i: ob["fichas"]["OGBERSER"][0][3].append("espada de vidro"), "trecho nao esta no texto")
    achou(lambda t, ob, c, s, i: i["tiara_kaira"].update(dono="OGBERSER"), "Kaira: 0 capacete(s)")


def item(uso=0, kit=0, forca=0, marcas=0, efeitos=()):
    d = bytearray(0x72 + 48 * len(efeitos))
    struct.pack_into("<I", d, 0x18, marcas)
    struct.pack_into("<I", d, 0x1E, uso)
    d[0x29], d[0x2B], d[0x2D], d[0x2F] = kit.to_bytes(4, "big")
    d[0x26] = forca
    struct.pack_into("<I", d, 0x6A, 0x72)
    struct.pack_into("<HH", d, 0x6E, 0, len(efeitos))
    for k, e in enumerate(efeitos):
        struct.pack_into("<HHii", d, 0x72 + 48 * k, e[0], 0, *e[1:])
    return bytes(d)


def test_quem_nao_pode_usar():
    bardo = (5, 2, 0x00200000, {}, 18)
    assert o.barrado(item(uso=1 << 6), bardo) == "classe" and o.barrado(item(uso=1 << 23), bardo) == "raca"
    assert o.barrado(item(kit=0x00200000), bardo) == "kit" and o.barrado(item(forca=19), bardo) == "forca"
    assert o.barrado(item(uso=1 << 30, kit=1, forca=18), bardo) == ""


class Jogo:
    def __init__(self, **itens):
        self.itens = itens

    def ler(self, nome, _):
        return self.itens.get(nome, b"")

    def nomes(self, _):
        return sorted(self.itens)


def test_capacete_com_bonus_e_referencia_errada_reprovam():
    gente = {n: (2, 7, 0, {}, 19) for n in o.QUEM}
    elmo = {"dono": "OGBERSER", "tipo": "capacete", "base": "a", "icone": "a"}
    assert "da bonus" in " ".join(o.faltas_dos_itens(Jogo(a=item(efeitos=[(7, 1, 48), (0, 1, 0)])), {"e": elmo}, gente))
    assert list(o.faltas_dos_itens(Jogo(a=item(efeitos=[(7, 1, 48)])), {"e": elmo}, gente)) == []
    assert "irremovivel" in " ".join(o.faltas_dos_itens(Jogo(a=item(marcas=1)), {"e": elmo}, gente))
    b = elmo | {"tipo": "bônus", "efeito": [37, 1, 0], "diz": "x", "fonte": "x", "conta": "x", "referencia": "r"}
    assert "nao e item de companheiro" in " ".join(o.faltas_dos_itens(Jogo(a=item(), r=item()), {"b": b}, gente))
    certo = Jogo(a=item(), r=item(efeitos=[(319, 0, 11)]), m=item(marcas=0x44, efeitos=[(37, 1, 0)]))
    assert list(o.faltas_dos_itens(certo, {"b": b}, gente)) == []
    assert "mais de um item com bonus" in " ".join(o.faltas_dos_itens(certo, {"b": b, "c": b}, gente))
    assert "falta ['fonte']" in " ".join(o.faltas_dos_itens(certo, {"b": b | {"fonte": ""}}, gente))


def arma(ataque=0, encanto=0, marcas=4, pericia=100, efeitos=()):
    d = bytearray(item(marcas=marcas, efeitos=efeitos))
    d[0x31] = pericia
    struct.pack_into("<I", d, 0x60, encanto)
    struct.pack_into("<IH", d, 0x64, len(d), 1)
    d += bytes(0x38)
    d[-0x38] = 1
    struct.pack_into("<h", d, len(d) - 0x38 + 0x14, ataque)
    struct.pack_into("<HH", d, len(d) - 0x38 + 0x16, 6, 1)
    return bytes(d)


def comparar(x, **jogo):
    gente = {n: (2, 7, 0, {}, 19) for n in o.QUEM}
    return " | ".join(o.faltas_da_comparacao(Jogo(**jogo), {"n": {"dono": "OGBERSER", **x}}, gente))


def test_o_comum_melhor_e_o_nosso_acima_do_magico_reprovam():
    nossa, magica = {"tipo": "arma", "base": "a", "soma": 0}, arma(3, 1, 0x44)
    assert comparar(nossa, a=arma(), m=magica) == ""
    assert "o comum b e melhor" in comparar(nossa, a=arma(), b=arma(1), m=magica)
    assert comparar({**nossa, "soma": 1}, a=arma(), b=arma(1), m=magica) == ""
    assert "nenhuma arma magica" in comparar({**nossa, "soma": 3}, a=arma(), m=magica)
    assert "e magica" in comparar(nossa, a=magica, m=arma(5, 2, 0x44))
    peca = {"tipo": "peça", "base": "a", "efeito": [28, 5, 0]}
    assert comparar(peca, a=item(marcas=4), m=item(marcas=0x44, efeitos=[(28, 5, 0)])) == ""
    assert "nenhum item magico da tanto" in comparar(peca, a=item(marcas=4), m=item(marcas=0x44, efeitos=[(28, 4, 0)]))


def test_trecho_que_nao_esta_no_texto_reprova():
    achou(lambda t, ob, c, s, i: i["botas_bodil"].update(trecho="voou sobre a neve"), "botas_bodil: o trecho nao esta")


def test_parte_pintada_sem_cor_reprova():
    gente, base = {n: (2, 7, 0, {}, 19) for n in o.QUEM}, Jogo(a=item(efeitos=[(7, 32, 0x35), (7, 32, 0x30)]))
    elmo = {"dono": "OGBERSER", "tipo": "capacete", "base": "a", "icone": "a", "cores": {"metal": 1}}
    assert "a base pinta ['armadura']" in " ".join(o.faltas_dos_itens(base, {"e": elmo}, gente))
    assert list(o.faltas_dos_itens(base, {"e": elmo | {"cores": {"metal": 1, "armadura": 1}}}, gente)) == []
