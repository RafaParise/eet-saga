import json

import criaturas_da_equipe as c

PAG = """<a>← All races</a><h2>At a glance</h2><b>Ability adjustments</b><i>DEX +1, STR -1</i><b>Infravision</b><i>none</i><b>Classes</b><i>Fighter</i>, <a>Thief</a><b>Multiclass</b>Fighter/Thief<b>Level limits</b>x"""
TAB = """<table><tr><th>Race</th><th>Fighter</th><th>Thief</th><th>Source</th></tr><tr><td>Pixie</td><td>7</td><td>12</td><td>PHBR10</td></tr>
<tr><td>Pixie</td><td>1</td><td>1</td><td>PHBR10</td></tr><tr><td>Outro</td><td>9</td><td>—</td><td>CGR1</td></tr></table>"""


def test_classes_partidas_pelo_glossario_saem_inteiras():
    d = c.pagina(PAG)
    assert d["Classes"] == "Fighter, Thief" and d["Multiclass"] == "Fighter/Thief"
    assert c.pt(d["Ability adjustments"]) == "Des +1, For -1" and c.pt(d["Classes"]) == "guerreiro, ladrão"


def test_limites_so_do_livro_e_a_primeira_linha_vale():
    assert c.limites(TAB) == {"Pixie": {"Fighter": "7", "Thief": "12"}}


def test_codigo_inexistente_reprova(tmp_path):
    cat = tmp_path / "c.json"
    todos = sorted(c.codigos())
    cat.write_text(json.dumps({"linhas": [["Magia", x.lower(), "n"] for x in todos[1:]]}))
    assert c.faltam(cat, ()) == [todos[0]]


def test_md_diz_o_que_falta(tmp_path):
    for s in c.LISTA:
        (tmp_path / f"{s}.html").write_text(PAG)
    (tmp_path / "wku.html").write_text(TAB)
    t = c.md(tmp_path)
    assert t.count("### ") == len(c.LISTA) and "guerreiro 7, ladrão 12" in t and "`UVPINV`" in t and "Voo, ilusão com som, Luzes Dançantes, ESP: o motor não tem" in t
    assert all(x[3] in (c.JA, c.FEITA, c.SERVE, c.FORA) and (x[5] or x[3] in (c.JA, c.FEITA)) for x in c.LISTA.values())  # fora ou por fazer sempre tem o motivo
    assert set(c.PAGINAS) == set(c.LISTA) and t.count("- Fonte: PHBR10, p. ") == len(c.LISTA) and "PHBR10, p. 51;" in t and "CONFERIR" not in t
