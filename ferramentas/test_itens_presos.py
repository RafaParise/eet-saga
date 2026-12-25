"""python3 -m pytest ferramentas/test_itens_presos.py"""
import itens_presos as ip

BOM = {"flags": 0x2C, "nome": "Espada", "icone": "isw", "avisa": False}
ITENS = {"bom": BOM, "preso": BOM | {"flags": 0x28}, "cego": BOM | {"icone": ""}, "mudo": BOM | {"nome": ""}, "praga": BOM | {"flags": 0x3C}, "avisado": BOM | {"flags": 0x3C, "avisa": True}, "tres1": BOM | {"nome": ""}}
LINHAS = {"tres1": {"bom", "preso", "xzbow07z", "dw#blank", "tres2"}, "tres2": {"cego"}}


def olha(f, presas=()):
    return {(c, i) for c, i, _ in ip.julgar(ITENS, f, set(presas), LINHAS, {"isw"})}


def test_cada_defeito_tem_o_seu_nome():
    f = {k: {"sto:x"} for k in ("bom", "preso", "cego", "mudo", "praga", "avisado")}
    assert olha(f) == {("PRESO", "preso"), ("INVISIVEL", "cego"), ("SEM NOME", "mudo"), ("MALDITO", "praga"), ("FANTASMA", "xzbow07z")}


def test_sorteio_abre_ate_o_fim_e_o_marcador_nao_e_item_sem_nome():
    assert olha({"tres1": {"are:x"}}) == {("PRESO", "preso"), ("INVISIVEL", "cego"), ("FANTASMA", "xzbow07z")}


def test_inimigo_nao_larga_o_preso():
    assert ("PRESO", "preso") not in olha({"tres1": {"cre:x"}})
    assert ("PRESO", "preso") in olha({"tres1": {"cre:x", "are:y"}})


def test_vaga_presa_da_ficha():
    assert ("PRESO", "bom") in olha({"bom": {"recruta:x"}}, [("bom", "recruta:x")])


def test_motivo_e_por_classe_e_nome_inteiro():
    m = [{"classe": "PRESO", "item": r"fam\w+", "motivo": "familiar"}]
    assert ip.motivo("PRESO", "famcat", m) and not ip.motivo("INVISIVEL", "famcat", m) and not ip.motivo("PRESO", "xfamcat", m)
