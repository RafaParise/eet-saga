"""juntar() do citados_a_venda.py: cada item citado acaba a venda, fora com motivo ou por decidir, e repetir nao muda nada (P339)"""
import pytest

c = pytest.importorskip("citados_a_venda")


def linha(i, decisao="CITADO", classe="UNICO", outros=()):
    return {**dict.fromkeys(c.CAMPOS, ""), "nome": i, "arquivo": i, "outros": list(outros), "decisao": decisao, "porque": "sw1h01, sw1h02", "classe": classe, "cita": [], "ler": []}


def test_juntar():
    velha = [{"nome": "velho", "arquivo": "velho", "outros": ["gemeo"]}]
    linhas = [linha("bom", outros=("bom2",)), linha("regisamu", classe="COMUM"), linha("versao", "VERSAO"), linha("bdarow03", "VERSAO", "PESSOAL"), linha("prova", outros=("prova2",)), linha("duvida", classe="DECIDIR"), linha("gemeo")]
    base, fora, falta = c.juntar(linhas, velha, {"prova2": "peca de historia"})
    assert {x["arquivo"]: x.get("classe") for x in base} == {"velho": None, "bom": "UNICO", "regisamu": "UNICO", "bdarow03": "COMUM"}
    assert fora["prova"] == "peca de historia" and "sw1h01" in fora["versao"] and len(falta) == 1 and falta[0].startswith("duvida")
    assert c.juntar(linhas, base, fora) == (base, fora, falta) and "cita" not in base[1]


def test_gemeo_e_mesmo_nome():
    velha = [{"nome": "Anel", "arquivo": "ohringwi", "outros": []}, {"nome": "Gram", "arquivo": "sw2h18", "outros": []}, {"nome": "Ticao", "arquivo": "ruim", "outros": []}]
    linhas = [{**linha("ring08"), "nome": "Anel"}, {**linha("sw2h17"), "nome": "Gram"}, {**linha("certo"), "nome": "Ticao"}]
    base, fora, falta = c.juntar(linhas, velha, {"ruim": "copia"})
    assert [x["arquivo"] for x in base] == ["ohringwi", "sw2h18", "ruim", "certo"] and base[0]["outros"] == ["ring08"]
    assert "sw2h18" in fora["sw2h17"] and "certo" not in fora and not falta and c.juntar(linhas, base, fora) == (base, fora, falta)
