import o_que_se_perde as t

F = [{"nome": "A", "variavel": "x"}, {"nome": "A", "variavel": "x"}, {"nome": "B", "variavel": "y"}]
Z = [{"prazo": "p1", "dias": [2.0, 1000.0], "perde": ["SAI"]}, {"prazo": "p2", "dias": [3.0], "perde": []}]
MF, MZ = {"_leia": "", "A|x": ["perde", "some"], "B|y": ["anda", "ok"]}, {"_leia": "", "p1": ["perde", "BG1", "ir", "sai"], "p2": ["perde", "BG1", "levar", "morre"]}


def test_tudo_lido_passa():
    assert t.faltas(F, Z, MF, MZ) == []


def test_candidata_sem_veredito_ou_por_conferir_reprova():
    assert t.faltas(F, Z, {"A|x": ["perde", ""]}, MZ) == ["missão sem veredito: B|y"]
    assert t.faltas(F, Z, {**MF, "B|y": ["conferir", ""]}, MZ) == ["missão sem veredito: B|y"]
    assert t.faltas(F, Z, MF, {"p2": MZ["p2"]}) == ["prazo sem veredito: p1"]


def test_veredito_de_prazo_que_o_jogo_nao_tem_mais_reprova():
    assert t.faltas(F, Z[:1], MF, MZ) == ["prazo que não existe no jogo: p2"]


def test_o_dia_vem_do_jogo_e_mil_dias_e_desligado():
    assert t.dias([2.0, 1000.0]) == "2 dias" and t.dias([1.0]) == "1 dia" and t.dias([3.0, 2.0, 8.3]) == "2, 3 ou 8,3 dias"


def test_le_as_tabelas_do_duet_por_jogo_e_nao_as_outras():
    x = "| 0 | S | fora | y | z | f | [Certo] |\n## Throne of Bhaal (caps)\n| # | Tipo | a | b | c | d | e |\n|---|---|---|---|---|---|---|\n| 1 | S | faz | perde | antes | [GB](http://x) | [Certo] |\n## Não achei\n| 2 | S | a | b | c | d | e |\n"
    assert t.guias(x) == [("Trono de Bhaal", "1", "S", "faz", "perde", "antes", "[Certo]")]


def test_o_documento_separa_o_que_foi_lido_no_jogo_do_que_e_de_guia():
    md = t.texto(F, Z, MF, MZ, [("Trono de Bhaal", "1", "S", "faz", "perde", "antes", "[Certo]")])
    assert md.index("2 dias") < md.index("Só nos guias") < md.index("| 1 | faz") and "B" not in [x.split(":")[0].strip("- *") for x in md.splitlines()]


def test_caso_de_guia_lido_sobe_para_a_tabela_conferida():
    gs = [("Trono de Bhaal", n, "S", "faz" + n, "perde", "antes", "[Certo]") for n in "12"]
    md = t.texto(F, Z, MF, MZ, gs, {"Trono de Bhaal|2": ["errado", "vai junto", []]})
    assert md.index("| Trono de Bhaal | 2 | faz2 | perde | **Errado:** vai junto |") < md.index("Só nos guias") < md.index("| 1 | faz1") and md.count("faz2") == 1


def test_evidencia_que_some_ou_aparece_reprova():
    jogo = {("a", "dlg"): ["a.dlg f1 FAZ LeaveParty()"], ("ab", "dlg"): ["ab.dlg f0 FAZ Enemy()"]}
    ver = lambda *e, v="certo": t.evidencias({"_leia": "", "J|1": [v, "", [list(x) for x in e]]}, lambda n, x: jogo.get((n, x), []), lambda x: ["a", "ab"])  # noqa: E731
    assert ver(("a.dlg", r"f1 .*leaveparty")) == [] == ver(("a.dlg", "f1"), ("!a.dlg", "Enemy"))
    assert ver(("a.dlg", "f2")) == ["guia J|1: sumiu em a.dlg: f2"] and ver(("z.dlg", "f1")) == ["guia J|1: sumiu em z.dlg: f1"]
    assert ver(("a.dlg", "f1"), ("!a*.dlg", "Enemy")) == ["guia J|1: apareceu em a*.dlg: Enemy"]
    assert ver(("!a.dlg", "Enemy")) == ver() == ver(("a.dlg", "f1"), v="talvez") == ["leitura de guia sem prova: J|1"]


def test_area_so_levanta_os_caminhos_quando_alguem_pede(monkeypatch):
    vezes = []
    monkeypatch.setattr(t, "Texto", lambda l: type("X", (), {"de": lambda self, n, e: [f"{n}.{e}"]})())
    monkeypatch.setattr(t, "levantar", lambda l: vezes.append(1) or {"porta": {("a", "b")}, "mapa": set(), "cena": {}})
    ler = t.leitor(None)
    assert ler("x", "dlg") == ["x.dlg"] and not vezes
    assert ler("a", "area") == ["PORTA a > b SEM VOLTA"] == ler("b", "area") and ler("q", "area") == [] and len(vezes) == 1
