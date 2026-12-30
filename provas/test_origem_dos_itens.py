from collections import defaultdict

import origem_dos_itens as o


def test_jogo_da_area_separa_a_arena():
    assert [o.jogo_da_area(a) for a in ("bg2600", "oh2000", "oh6460", "oh8100", "oh9310", "ar0500", "ar4500", "bd1000", "id3601", "iw5100", "tu0015")] == \
        ["BG1", "BG1", "BG2", None, None, "BG2", "ToB", "SoD", "IWD1", "IWD2", None]


def grafo():
    g = object.__new__(o.Grafo)
    g.liga, g.da, g.inicio = defaultdict(set), defaultdict(set), defaultdict(set)
    g.sorteio, g.vende, g.balcao = {}, defaultdict(set), {}
    g.tem = {t: set() for t in ("cre", "dlg", "bcs", "spl", "itm", "eff", "sto")}
    return g


def test_caminho_por_sorteio_por_loja_e_o_que_ninguem_alcanca():
    g = grafo()
    g.tem["itm"] = {"bishop", "jarra", "arpa", "solto"}
    g.sorteios({"rndtres": "2DA\n*\n 1 2\nud2tres bishop *\n"})
    g.inicio["are", "id6005"], g.inicio["are", "iw5000"] = {"IWD1"}, {"IWD2"}
    g.poe(("are", "id6005"), {"ud2tres"})
    g.liga["are", "iw5000"].add(("sto", "nym"))
    g.balcao = {"nym": {"jarra"}, "genio": {"arpa"}}
    g.liga["sto", "nym"].add(("itm", "jarra"))
    g.liga["itm", "jarra"].add(("sto", "genio"))   # o mercador que sai do item
    g.poe(("cre", "ninguem"), {"solto"})
    r = g.andar()
    assert r["bishop"] == {"IWD1": "sorteio ud2tres < are id6005"} and set(r["solto"]) == {"?"}
    assert g.nas_lojas["jarra"] == {"IWD2": "nym"} and g.nas_lojas["arpa"] == {"IWD2": "genio"}


def test_conversa_so_liga_o_que_ela_cria_ou_abre():
    g = grafo()
    assert g.do_texto('SetGlobal("ORC","GLOBAL",1) CreateCreature("orc01",[1.2],3) ActionOverride("X",StartCutScene("cut1")) LeaveAreaLUA("AR0500","",[1.2],3)') == {"orc01", "cut1"}


def test_unico_vendido_antes_de_onde_se_acha():
    assert o.cedo("BG1", {"IWD1": ""}) == ["IWD1"] and o.cedo("BG2", {"BG1": "", "SoD": ""}) == [] and o.cedo("ToB", {"ToB": ""}) == []


def test_le_a_lista_e_para_no_que_ficou_de_fora():
    md = "## BG1: 1\n\n| Loja | Tipo | Item | Arquivo | Preço | Classe | Onde ainda se acha |\n|---|---|---|---|---|---|---|\n| highhedg | anel | Anel | ringelf | 15200 | único | em lugar nenhum |\n## Ficam de fora: 1\n\n| Arquivo | Motivo |\n|---|---|\n| x | y |\n"
    assert o.ler_lista(md) == [("BG1", "highhedg", "Anel", "ringelf", "único", "em lugar nenhum")]


def test_completar_soma_e_nao_apaga_o_motivo_de_la(tmp_path):
    import json
    (tmp_path / "venda-fora.json").write_text('{"a": "motivo de la"}')
    (tmp_path / "venda-origem.json").write_text('{"b": "BG2", "z": "BG2"}')
    o.completar(tmp_path, [("BG1", "x", "A", "a", "", ["BG2"], "loja ohnsdwm"), ("BG1", "x", "B", "b", "", ["BG2"], "loja ohnsdwm")], [("BG1", "x", "F", "f", "", ["BG2"], "itm f1 < itm f0")],
                [("BG1", "x", "R", "r", "", ["IWD1"], "sorteio t < dlg coranj < bcs q"), ("BG1", "x", "S", "s", "", ["IWD2"], "sorteio t < are iw1")])
    fora, origem = (json.loads((tmp_path / n).read_text()) for n in ("venda-fora.json", "venda-origem.json"))
    assert fora["a"] == "motivo de la" and "armeiro" in fora["b"] and "f1" in fora["f"] and origem == {"z": "BG2", "r": "IWD1", "s": "IWD2"}


def test_tesouro_dado_por_companheiro_vale_so_no_jogo_dele():
    assert set(o.so_do_tesouro({"BG1": "sorteio t < dlg coranj < x", "IWD1": "sorteio t < are id1", "ToB": "sorteio t < dlg hexxatj < y"})) == {"IWD1"}
    assert set(o.so_do_tesouro({"BG1": "are bg1", "IWD1": "sorteio t < are id1"})) == {"BG1", "IWD1"}


def test_area_so_nos_campos_de_nome():
    d = b"x" * 4 + b"aran\0\0\0\0" + b"zz" + b"baranor\0" + b"\0" * 10  # um nome no campo 4 e um texto fora dele
    assert list(o.campos(d, 0, 1, 32, (4,))) == ["aran"] and list(o.campos(d, 0, 1, 32, (24,))) == []
