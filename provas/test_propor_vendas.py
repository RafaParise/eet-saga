import propor_vendas as p


def test_comeco_nunca_antes_de_existir():
    assert p.comeco("BG1") == p.comeco("Icewind Dale 1") == p.comeco("") == p.comeco("Black Pits 2") == 0
    assert p.comeco("Icewind Dale 2") == p.comeco("BG2") == 2
    assert p.comeco("Trono de Bhaal (so sorteio)") == 3


def test_preco():
    assert p.preco_sugerido(0, True, [100, 200, 300]) == (200, "era 0")
    assert p.preco_sugerido(99, True, [100, 200, 300]) == (200, "era 99")
    assert p.preco_sugerido(100, True, [900, 900, 900]) == (100, "")
    assert p.preco_sugerido(1, False, [900, 900, 900]) == (1, "")  # bota velha custa 1 mesmo
    assert p.preco_sugerido(0, True, [100, 200]) == (0, "A MAO")
    assert p.preco_sugerido(0, True, [0, 0, 0, 100]) == (0, "A MAO")  # vendido de graca nao serve de medida
    assert p.preco_sugerido(90, True, [10, 20, 30]) == (90, "")  # a mediana nunca barateia


def test_jogo_pelo_preco():
    teto = {"BG1": 500, "SoD": 500, "BG2": 5000, "ToB": 9000}
    assert p.jogo_pelo_preco(500, 0, teto) == "BG1"
    assert p.jogo_pelo_preco(501, 0, teto) == "BG2"
    assert p.jogo_pelo_preco(10, 2, teto) == "BG2"
    assert p.jogo_pelo_preco(99999, 0, teto) == p.jogo_pelo_preco(10, 0, {}) == "ToB"


def test_jogo_pela_forca_pede_dois_de_outro_nome():
    vazio = {"SoD": {}, "BG2": {}, "ToB": {}}
    um_so = {"BG1": {"voa": {"capa a": 3}}, **vazio}
    dois = {"BG1": {"voa": {"capa a": 3, "capa b": 2}}, **vazio}
    assert p.jogo_pela_forca({"voa": 2}, "capa c", 0, dois)[0] == "BG1"
    assert p.jogo_pela_forca({"voa": 3}, "capa c", 0, dois)[0] == "ToB"
    assert p.jogo_pela_forca({"voa": 1}, "capa c", 0, um_so)[0] == "ToB"  # a clck31 sozinha no BG1 nao abre a porta
    assert p.jogo_pela_forca({"voa": 1}, "capa b", 0, dois)[0] == "ToB"  # ele mesmo nao conta
    assert p.jogo_pela_forca({}, "x", 1, dois)[0] == "SoD"


def test_classe():
    assert p.classe(True, {"are:x", "recruta:khalid7"}, False) == "PESSOAL"
    assert p.classe(False, {"cre:corwin", "recruta:corwin"}, False) == "PESSOAL"
    assert p.classe(False, {f"cre:{k}" for k in range(9)} | {"recruta:x"}, False) == "COMUM"
    assert p.classe(True, {"are:x"}, False) == "UNICO"
    assert p.classe(True, {"are:x"}, True) == "COMUM"  # flecha com nome proprio se gasta
    assert p.classe(False, set(), False) == "COMUM"


def test_loja_do_tipo():
    assert p.loja_do_tipo({"b": 3, "a": 3, "c": 1}) == "a"
    assert p.loja_do_tipo({"b": 3, "c": 1}, {"c", "z"}) == "c"
    assert p.loja_do_tipo({}, {"c"}) == ""


def test_primeiro_que_passa():
    assert p.primeiro_que_passa("SoD", lambda j: "" if j == "ToB" else "forte") == ("ToB", ["SoD: forte", "BG2: forte"])
    assert p.primeiro_que_passa("BG2", lambda j: "forte") == ("", ["BG2: forte", "ToB: forte"])


def anel(arq, ca, momento=1, preco=1000, **k):
    c = {"num": {"CA": ca}, "tem": set(), "ruim": set(), "duvida": set()}
    return {"arq": arq, "nome": arq, "lugar": "anel", "momento": momento, "nivel": 0, "preco": preco, "encanto": None, "magico": True, "maldito": False, "peso": 0, "proibe": set(), "botoes": {}, "classes": {"mago": c, "ladrao": c}, **k}


def test_vestidos():
    v = p.Vestidos([anel("um", 1), anel("dois", 2, momento=20)], {"a": anel("a", 3)})
    assert v.reprova("nao existe", "BG1", 1) == ""
    assert v.reprova("a", "BG1", 1000) == "vence 1 de 1"
    outros = [anel(f"r{k}", 9) for k in range(9)]
    v = p.Vestidos([anel("um", 1, preco=2000), *(x | {"momento": 1, "preco": 99999} for x in outros)], {"a": anel("a", 3)})
    assert v.reprova("a", "BG1", 1000) == "deixa dominado um"
    assert v.reprova("a", "BG1", 4001) == ""  # custa mais que o dobro: e progressao


def test_enfeite():
    nada = {"num": {}, "tem": set(), "ruim": set(), "duvida": set()}
    v = p.Vestidos([], {"a": anel("a", 3), "b": anel("b", 0) | {"classes": {"mago": nada}}, "c": anel("c", 0, lugar="armadura") | {"classes": {"mago": nada}}})
    assert [v.enfeite(n) for n in ("a", "b", "c", "arma")] == [False, True, False, False]


def test_a_aceita_entra_na_bancada():
    v = p.Vestidos([], {"forte": anel("forte", 3), "fraco": anel("fraco", 1)})
    assert v.reprova("fraco", "BG1", 1000) == ""
    v.aceita("forte", "BG1", 1000)
    assert v.reprova("fraco", "BG1", 1000) == "ja nasce dominado por forte"
    assert v.reprova("fraco", "BG1", 1000, novo=False) == ""
    assert v.reprova("fraco", "BG1", 100) == ""  # dez vezes mais barato: e progressao


def test_tabela_conta_e_separa():
    x = {"nome": "Azul|1", "arquivo": "a", "tipo": "anel", "vende": "BG2", "loja": "l", "preco": 5, "nota": "", "motivo": "", "classe": "UNICO", "sai": []}
    t = p.tabela([x, {**x, "nota": "A MAO", "classe": "DECIDIR"}], {"l": "Ribald"})
    assert "2 nomes: unico 1, decidir 1." in t
    assert "## BG2, Ribald (l): 1" in t and "## A decidir: 1" in t and "Azul/1" in t and "5 (à mão)" in t and "ninguém entrega" in t


def test_pasta_que_nao_e_jogo(tmp_path):
    assert p.main([str(tmp_path)]) == 2
