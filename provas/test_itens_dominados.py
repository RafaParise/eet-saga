import struct

import pytest

import itens_dominados as d

E = {"op": 0, "alvo": 1, "p1": 0, "p2": 0, "dur": 0, "chance": 1.0, "res": "", "n": 0, "lados": 0, "salva": 0, "bs": 0, "esp": 0}
TODAS = tuple(d.CLASSES)


def veste(*efs, existe=lambda n: True):
    v = d.vazio()
    for op, a, b, *r in efs:
        d.por_efeito(v, {**E, "op": op, "p1": a, "p2": b, "res": r[0] if r else ""}, existe)
    return v


def item(nome, *efs, classes=TODAS, **mais):
    return {"arq": nome[:8].lower(), "nome": nome, "lugar": "anel", "magico": True, "maldito": False, "encanto": None, "preco": 1000, "peso": 0, "momento": 1, "proibe": set(), "botoes": {}, "classes": {c: veste(*efs) for c in classes}, **mais}


def listas(*itens, **k):
    return {n: [z["a"]["nome"] for z in v] for n, v in d.julgar(list(itens), **k).items() if v}


FRACO, FORTE = item("Fraco", (0, 1, 0)), item("Forte", (0, 2, 0))


def test_pior_em_tudo_e_defeito_e_o_melhor_nao():
    assert listas(FRACO, FORTE) == {"defeito": ["Fraco"]}


def test_iguais_em_tudo_nao_acusa_ninguem():
    assert listas(FRACO, item("Outro", (0, 1, 0))) == {}


@pytest.mark.parametrize("so_dele", [(30, 5, 0), (101, 0, 5), (999, 1, 1), (232, 0, 0, "abc")])
def test_uma_coisa_so_dele_absolve(so_dele):
    assert listas(item("Fraco", (0, 1, 0), so_dele), FORTE) == {}


def test_duvida_igual_nos_dois_nao_absolve():
    assert listas(item("Fraco", (0, 1, 0), (999, 1, 1)), item("Forte", (0, 2, 0), (999, 1, 1))) == {"defeito": ["Fraco"]}


@pytest.mark.parametrize("prejuizo", [(145, 0, 0), (319, 11, 5), (60, 20, 0), (30, -10, 0), (93, 1, 0)])
def test_prejuizo_do_melhor_absolve(prejuizo):
    assert listas(FRACO, item("Forte", (0, 2, 0), prejuizo)) == {}


@pytest.mark.parametrize("b", [{"momento": 20}, {"preco": 2001}, {"peso": 5}, {"proibe": {"bit 1"}}, {"maldito": True}])
def test_o_que_impede_a_comparacao(b):
    assert "defeito" not in listas(FRACO, item("Forte", (0, 2, 0), **b))


def test_preco_ate_o_dobro_e_peso_abaixo_do_limite_contam():
    assert listas(FRACO, item("Forte", (0, 2, 0), preco=2000, peso=4)) == {"defeito": ["Fraco"]}


def test_encanto_maior_e_progressao_e_desconhecido_nao_absolve():
    a = item("Fraco", (0, 1, 0), encanto=1)
    assert listas(a, item("Forte", (0, 2, 0), encanto=2)) == {}
    assert listas(a, FORTE) == {"defeito": ["Fraco"]}


def test_encanto_vem_do_nome_e_depois_do_arquivo():
    z = bytearray(0x72)
    struct.pack_into("<I", z, 0x60, 3)
    assert (d.encanto("Broquel +1, +4 contra projéteis", z), d.encanto("Broquel", z), d.encanto("Broquel", bytes(0x72))) == (1, 3, None)


def test_por_classe():
    so_mago = item("Forte", (0, 2, 0), classes=("mago",))
    assert listas(FRACO, so_mago) == {"parcial": ["Fraco"]}
    assert listas(item("Fraco", (0, 1, 0), classes=("mago",)), so_mago) == {"defeito": ["Fraco"]}
    assert listas(item("Fraco", (0, 1, 0), classes=("mago", "bardo")), so_mago, item("Lira", (0, 3, 0), classes=("bardo",))) == {"defeito": ["Fraco"]}


def test_generico_e_sem_efeito_vao_para_a_lista_deles():
    assert listas(item("Anel +1", (0, 1, 0)), FORTE) == {"generico": ["Anel +1"]}
    assert listas(item("Braçais CA 7", (0, 1, 0)), FORTE) == {"generico": ["Braçais CA 7"]}
    assert listas(item("Enfeite"), FORTE) == {"sem_efeito": ["Enfeite"]}


def test_o_mesmo_nome_conta_uma_vez_e_uma_copia_livre_absolve():
    assert listas(FRACO, {**FRACO, "arq": "copia"}, FORTE) == {"defeito": ["Fraco"]}
    livre = {**item("Fraco", (30, 50, 0)), "arq": "livre"}
    assert listas(FRACO, livre, FORTE) == {"parcial": ["Fraco"]}


def test_versao_pior_de_mesmo_nome():
    assert listas({**FRACO, "arq": "velho"}, item("Fraco", (0, 2, 0))) == {"versao": ["Fraco"]}


def test_comum_e_maldito_ficam_fora():
    assert listas(item("Fraco", (0, 1, 0), magico=False), item("Preso", (0, 1, 0), maldito=True), FORTE) == {}


def test_valor_fixo_contra_soma_nao_se_compara():
    assert listas(item("Fraco", (44, 1, 0)), item("Forte", (44, 19, 1))) == {}
    assert listas(item("Fraco", (44, 19, 1)), item("Forte", (44, 20, 1))) == {"defeito": ["Fraco"]}


def test_ca_por_tipo_e_salvaguarda_geral():
    assert listas(item("Fraco", (0, 2, 2)), FORTE) == {"defeito": ["Fraco"]}
    assert listas(item("Fraco", (0, 3, 2)), FORTE) == {}
    assert listas(item("Fraco", (33, 1, 0)), item("Forte", (325, 1, 0))) == {"defeito": ["Fraco"]}


def test_barreira_a_magia_que_nao_existe_nao_vale_nada():
    assert not veste((206, 0, 0, "nada"), existe=lambda n: False)["tem"] and veste((206, 0, 0, "spwi304"))["tem"]


def test_poder_de_usar():
    luz = {("luz",): (3, 0)}
    assert listas({**FRACO, "botoes": luz}, FORTE) == {}
    assert listas({**FRACO, "botoes": luz}, {**FORTE, "botoes": {("luz",): (2, 0)}}) == {}
    assert listas({**FRACO, "botoes": luz}, {**FORTE, "botoes": luz}) == {"defeito": ["Fraco"]}


def itm(cat, marcas=0x44, encanto=0, dado=0):
    z = bytearray(0x72 + 0x38)
    z[:8] = b"ITM V1  "
    struct.pack_into("<IH", z, 0x18, marcas, cat)
    struct.pack_into("<i", z, 0x54, 1)
    struct.pack_into("<I", z, 0x60, encanto)
    struct.pack_into("<IHI", z, 0x64, 0x72, 1, 0xAA)
    struct.pack_into("<I", z, 0x6A, 0xAA)
    z[0x72 + 0x16], z[0x72 + 0x18] = dado, 1
    return bytes(z)


class Leitor:
    ler = staticmethod(lambda n, t: b"")
    txt = staticmethod(lambda n: "texto" if n == 1 else "Nome")


def lido(*a, **k):
    return d.ler_item(Leitor, "x", itm(*a, **k))


def test_elmo_protege_de_critico_e_a_pedra_ioun_nao():
    tem = lambda x: "protege de golpe critico" in x["classes"]["guerreiro"]["tem"]  # noqa: E731
    assert tem(lido(7)) and not tem(lido(7, marcas=0x44 | d.CRITICO)) and not tem(lido(10)) and tem(lido(10, marcas=0x44 | d.CRITICO))


def test_municao_que_fere_como_mais_cinco_nao_perde_da_comum():
    certeira, comum = ({**lido(5, encanto=e, dado=z), "nome": n, "arq": n, "momento": 1, "preco": 1, "encanto": None} for e, z, n in ((5, 6, "Certeira"), (0, 8, "Comum")))
    assert listas(certeira, comum) == {}
    assert listas({**certeira, "classes": {"mago": comum["classes"]["mago"]}}, comum) == {}


def test_so_entra_o_que_se_larga_e_tem_descricao():
    assert lido(10, marcas=0x40) is None and lido(20) is None and lido(10)["lugar"] == "anel"
