"""Testes da texto_e_desenho.py com jogo e textos inventados (nenhum arquivo nem frase de jogo)."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cor_e_figura as c  # noqa: E402
import texto_e_desenho as t  # noqa: E402
from test_cor_e_figura import AZUL, CINZA, GRAUS, VERMELHO, Falso, bam, itm  # noqa: E402

ICONE = {"CZ": bam([9] * 50, {9: CINZA}), "AZ": bam([9] * 50, {9: AZUL}), "VM": bam([9] * 50, {9: VERMELHO})}


@pytest.fixture(autouse=True)
def graus(monkeypatch):
    monkeypatch.setattr(c, "degrades", lambda j: GRAUS)


def jogo(**itens):
    """{código: (ícone, cor do metal)}; a figura é 80% metal e 20% couro cinza"""
    return t.Jogo(Falso({n: itm(tintas=((0x10, cor), (0x14, 0)), icone=ic) for n, (ic, cor) in itens.items()}, ICONE))


def ficha(n, texto, nome="Coisa"):
    return {"item": n, "nome": nome, "texto": texto}


def roda(j, textos, **orig):
    return t.levanta(j, [ficha(n, x) for n, x in textos.items()], orig)


@pytest.mark.parametrize("frase,peca", [
    ("A lâmina negra corta.", {"preto": "lâmina negra"}), ("Feita de escamas de dragão vermelho", {"vermelho": "escamas vermelho"}),
    ("O elmo é completamente azul", {}), ("O elmo é azul", {"azul": "elmo azul"}), ("um escudo esmaltado branco", {"branco": "escudo branco"}),
    ("O dragão negro dormia", {}), ("os magos vermelhos de lá", {}), ("na lua prateada", {}), ("Forjada de gelo", {"gelo": "forjada de gelo"}),
    ("moedas de ouro", {}), ("espada de prata", {"prateado": "espada de prata"}), ("armadura de couro", {}), ("cabeça de ferro de verdade", {}),
    ("um escudo de madeira ou metal", {}), ("um escudo de madeira", {"marrom": "escudo de madeira"})])
def test_so_vale_a_cor_da_propria_peca(frase, peca):
    assert t.diz("Coisa", frase)[0] == peca


def test_o_nome_tambem_diz():
    assert t.diz("Machado Dourado", "")[0] == {"dourado": "machado dourado"}


def test_detalhe_fica_separado_e_nao_repete_a_peca():
    assert t.diz("", "Runas azuis na lâmina. Um brilho vermelho.") == ({}, {"azul": "runas azuis", "vermelho": "brilho vermelho"})
    assert t.diz("", "A lâmina azul tem runas azuis") == ({"azul": "lâmina azul"}, {})


def test_frase_do_tipo_nao_conta():
    textos = [f"Um cabo e lâmina negra. Peça {i}" for i in range(5)]
    fora = t.genericas(textos)
    assert t.diz("", textos[0], fora) == ({}, {}) and not t.genericas(textos[:4])
    assert not t.genericas([textos[0]] * 9)  # o mesmo texto em vários itens é um texto só


@pytest.mark.parametrize("rgb,sim,nao", [
    ((10, 10, 12), "preto", "azul"), ((240, 240, 240), "branco", "cinza vivo"), ((200, 30, 30), "vermelho", "dourado"), ((30, 60, 200), "azul", "verde"), ((30, 160, 50), "verde", "azul"),
    ((205, 165, 50), "dourado", "vermelho"), ((150, 150, 150), "prateado", "branco"), ((110, 70, 35), "marrom", "azul"), ((130, 40, 150), "roxo", "verde"), ((180, 215, 235), "gelo", "vermelho"),
    ((225, 210, 170), "osso", "preto"), ((180, 110, 50), "bronze", "preto")])
def test_faixas_de_cor(rgb, sim, nao):
    assert sim in t.cores_de(rgb) and nao not in t.cores_de(rgb)


def test_toda_palavra_tem_faixa():
    todas = {p for r in range(0, 256, 17) for g in range(0, 256, 17) for b in range(0, 256, 17) for p in t.cores_de((r, g, b))}
    assert set(t.PALAVRAS) | set(t.MATERIAIS.values()) == todas


OUTROS = {f"C{i}": ("CZ", 0) for i in range(4)}
MUDOS = dict.fromkeys(OUTROS, "nada a dizer")


def test_tudo_certo_nao_acusa():
    assert roda(jogo(X=("AZ", 1), **OUTROS), {"X": "lâmina azul", **MUDOS})[0] == []


def test_figura_errada_ganha_tinta():
    a = roda(jogo(X=("AZ", 2), Y=("AZ", 1), **OUTROS), {"X": "lâmina azul", "Y": "lâmina azul", **MUDOS})[0]
    assert [(x["item"], x["onde"], x["estado"], x["tinta"][:3]) for x in a] == [("X", "FIGURA", "aberto", (0, 2, 1))]
    s = t.tph(a, {"X": "arma"})
    assert re.search(r"match_parameter1 = 2 match_parameter2 = 16 parameter1 = 1 END // era 2", s)


def test_icone_errado_e_os_dois():
    j = jogo(X=("CZ", 1), Z=("CZ", 0), **{f"B{i}": ("AZ", 1) for i in range(4)}, **OUTROS)
    a = roda(j, {"X": "lâmina azul", "Z": "lâmina azul", **{f"B{i}": "lâmina azul" for i in range(4)}, **MUDOS})[0]
    assert [(x["item"], x["onde"], "tinta" in x) for x in a] == [("X", "ÍCONE", False), ("Z", "OS DOIS", False)]


def test_medida_que_nao_separa_vira_duvida():
    # todo mundo é azul, cite ou não: a palavra não prova nada
    a, _, ctl, _ = roda(jogo(X=("AZ", 2), **{f"C{i}": ("AZ", 1) for i in range(4)}), {"X": "lâmina azul", **MUDOS})
    assert ctl["azul"] == (1, 1, 1) and [x["estado"] for x in a] == ["dúvida"] and "tinta" not in a[0]


def test_original_que_mostrava_fica_aberto_e_o_que_nao_mostrava_e_motivo():
    textos = {"X": "lâmina azul", "Y": "lâmina azul", **MUDOS}
    j = jogo(X=("AZ", 2), Y=("AZ", 1), **OUTROS)
    a = roda(j, textos, BG=jogo(X=("AZ", 1)))[0]
    assert a[0]["estado"] == "aberto" and a[0]["motivo"] == "MOSTRAVA: BG (figura 80%); aqui figura 0%"
    a = roda(j, textos, BG=jogo(X=("AZ", 2)))[0]
    assert a[0]["estado"] == "com motivo" and a[0]["motivo"] == "de fábrica: BG; aqui figura 0%"
    a = roda(j, textos, BG=jogo(X=("AZ", 2)), IWD=jogo(X=("AZ", 1)))[0]
    assert a[0]["motivo"] == "MOSTRAVA: IWD (figura 80%); aqui figura 0%"
    assert roda(j, textos, BG=jogo(W=("CZ", 1)))[0][0]["motivo"].startswith("não existe no comprado")


def test_tinta_unica_nao_ganha_sugestao():
    j = t.Jogo(Falso({"X": itm(tintas=((0xFF, 2),), icone="AZ"), "Y": itm(tintas=((0xFF, 1),), icone="AZ"), **{n: itm(icone="CZ") for n in OUTROS}}, ICONE))
    a = roda(j, {"X": "lâmina azul", "Y": "lâmina azul", **MUDOS})[0]
    assert [(x["item"], "tinta" in x) for x in a] == [("X", False)]


def test_detalhe_que_falta_so_informa():
    a, d, _, _ = roda(jogo(X=("CZ", 0)), {"X": "runas azuis"})
    assert a == [] and d == [("X", "azul", "runas azuis")]


def test_relatorio_nao_leva_frase_do_jogo():
    a, d, ctl, f = roda(jogo(X=("AZ", 2), Y=("AZ", 1), **OUTROS), {"X": "SEGREDO COMPRADO, lâmina azul de outrora", "Y": "lâmina azul", **MUDOS})
    s = t.relatorio(a, d, ctl, f, 6)
    assert "SEGREDO" not in s and "outrora" not in s and "couro" in s + t.cf.PARTES[4]


def test_ficha_de_item_que_nao_existe_nao_quebra():
    assert roda(jogo(**OUTROS), {"SUMIU": "lâmina azul", **MUDOS})[3] == 0


def test_portado_com_outro_nome_se_acha_pelo_icone():
    textos = {"X": "lâmina azul", "Y": "lâmina azul", **MUDOS}
    j = jogo(X=("AZ", 2), Y=("AZ", 1), **OUTROS)
    assert roda(j, textos, IWD=jogo(VELHO=("AZ", 2)))[0][0]["motivo"].startswith("de fábrica: IWD")
    assert roda(j, textos, IWD=jogo(VELHO=("AZ", 1)))[0][0]["motivo"].startswith("MOSTRAVA: IWD")


def test_diferenca_de_um_fio_nao_e_mudanca_nossa():
    v = {"ícone": {"azul": 0.11}, "figura": None}
    assert t.motivo("ÍCONE", "azul", v, {"BG": {"ícone": {"azul": 0.13}, "figura": None}})[0]
    assert not t.motivo("ÍCONE", "azul", v, {"BG": {"ícone": {"azul": 0.22}, "figura": None}})[0]


def test_o_que_o_remendo_da_tinta_original_ja_resolve_sai_da_lista():
    textos = {"X": "lâmina azul", "Y": "lâmina azul", **MUDOS}
    j, bg = jogo(X=("AZ", 2), Y=("AZ", 1), **OUTROS), jogo(X=("AZ", 1))
    a = t.levanta(j, [ficha(n, x) for n, x in textos.items()], {"BG": bg}, {"X"})[0]
    assert a[0]["estado"] == "com motivo" and a[0]["motivo"].startswith("o tinta_original.tph resolve") and "tinta" not in a[0]


def test_escudo_no_texto_do_mangual_e_o_do_inimigo():
    assert t.diz("", "quebra escudo de ferro. O elmo negro", (), "mangual") == ({}, {})
    assert t.diz("", "escudo de ferro", (), "escudo grande")[0] and t.diz("", "lâmina negra", (), "mangual")[0]
    assert t.diz("", "espada negra", (), "espada longa, bastarda, katana")[0] and t.diz("", "espada negra", (), "estrela da manhã") == ({}, {})


def test_o_provador_sabe_o_que_o_remendo_promete():
    from provar_remendo_tinta import esperado
    a = [{"item": n, "texto": "lâmina azul", "tinta": (0, 2, 1, 0.0)} for n in ("X", "Y-1")]
    s = t.tph(a, {"X": "arma", "Y-1": "escudo"})
    antes = [(7, 2, 0x10, 1, 2), (7, 2, 0x20, 1, 2), (9, 2, 0x10, 1, 2)]
    assert esperado(s, "X", antes) == [(7, 1, 0x10, 1, 2), (7, 2, 0x20, 1, 2), (9, 2, 0x10, 1, 2)]
    assert esperado(s, "Y-1", antes)[1][1] == 1 and esperado(s, "Z", antes) is None


def test_a_copia_leva_a_mesma_tinta_e_cor_posta_depois_fica():
    s = t.tph([{"item": "Z0SWDBRC", "texto": "adamantina preta", "tinta": (5, 27, 29, 0.0)}], {"Z0SWDBRC": "arma"})
    assert re.findall(r"COPY_EXISTING ~(.+?)\.itm~", s) == ["Z0SWDBRC", "UVJ601"] and s.count("match_parameter1 = 27 match_parameter2 = 21 parameter1 = 29 ") == 2


def nu(letras="S1", tipo=20):
    return itm(tipo=tipo, letras=letras, tintas=())


def test_item_sem_tinta_ganha_as_do_irmao_ou_as_da_tabela():
    j = t.Jogo(Falso({"X": nu(), "IRMAO": itm(tintas=((0x10, 1), (0x14, 2))), "Y": nu(), "PRONTO": itm(tintas=((0x10, 2),))}, ICONE))
    novas, ruins = t.sem_tinta(j, {"X": "IRMAO", "Y": ("azul", {0: 1, 4: 0}), "PRONTO": ("azul", {0: 1, 4: 0}), "SUMIU": "IRMAO"})
    assert ruins == [] and novas == {"X": {0x10: 1, 0x14: 2}, "Y": {0x10: 1, 0x14: 0}}


@pytest.mark.parametrize("regra,queixa", [
    (("azul", {0: 1}), "couro sem tinta"), (("azul", {0: 0, 4: 0}), "não mostra azul"), ("OUTRO", "não serve de irmão"), ("MUDO", "não serve de irmão"), ("NADA", "não serve de irmão")])
def test_tabela_errada_e_recusada(regra, queixa):
    j = t.Jogo(Falso({"X": nu(), "OUTRO": itm(tipo=16, tintas=((0x10, 1),)), "MUDO": nu()}, ICONE))
    assert any(queixa in r for r in t.sem_tinta(j, {"X": regra})[1])


def test_sem_desenho_e_recusado():
    j = t.Jogo(Falso({"X": nu(letras="ZZ")}, ICONE))
    assert t.sem_tinta(j, {"X": ("azul", {0: 1, 4: 0})})[1] == ["X: sem desenho (figura)", "X: sem desenho (mapa)"]


def test_o_remendo_acrescenta_sem_dobrar_e_o_provador_confere():
    from provar_remendo_tinta import esperado
    s = t.tph([{"item": "A", "texto": "lâmina azul", "tinta": (0, 2, 1, 0.0)}], {"A": "arma"}, {"X": {0x34: 5, 0x30: 9}})
    assert s.index("DELETE_EFFECT") < s.index("ADD_ITEM_EQEFFECT") and s.count("ADD_ITEM_EQEFFECT") == 2
    assert esperado(s, "X", [(9, 3, 0x30, 1, 2)]) == [(9, 3, 0x30, 1, 2), (7, 9, 0x30, 1, 2), (7, 5, 0x34, 1, 2)]
    assert esperado(s, "A", [(7, 2, 0x10, 1, 2)]) == [(7, 1, 0x10, 1, 2)]


def test_motivo_escrito_vale_so_para_o_icone_olhado():
    a = [{"item": "X", "cor": "azul", "ícone": "IX", "estado": "aberto", "motivo": "m"}, {"item": "X", "cor": "azul", "ícone": "OUTRO", "estado": "aberto", "motivo": "m"}]
    assert [x["estado"] for x in t.com_motivos(a, {"X azul IX": "visto"})] == ["com motivo", "aberto"]
