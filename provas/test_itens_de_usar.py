import itens_de_usar as u


def ef(op, p1=0, p2=0, dur=600, tempo=0, res="", **k):
    return {"op": op, "alvo": 1, "p1": p1, "p2": p2, "dur": dur, "tempo": tempo, "chance": 1.0, "res": res, "n": 0, "lados": 0, "salva": 0, "bs": 0, "esp": 0, **k}


def item(arq, nome, *efs, tipo="pocao", preco=100, momento=1, uso=0):
    return {"arq": arq, "nome": nome, "tipo": tipo, "usos": [(5, 1, 1, list(efs))], "uso": uso, "momento": momento, "preco": preco}


def d(*itens, preco=1.1, existe=lambda r, t: True):
    return {n: z["decisao"] for n, z in u.julgar(list(itens), existe, preco).items()}


CURA9, CURA27 = item("a", "Cura", ef(17, 9, tempo=1)), item("b", "Cura Extra", ef(17, 27, tempo=1))


def test_dominado_pela_forca_e_pela_duracao():
    assert d(CURA9, CURA27) == {"cura": "DOMINADO", "cura extra": "CERTO"}
    assert d(item("a", "F1", ef(44, 2, 0, 600)), item("b", "F2", ef(44, 2, 0, 1200))) == {"f1": "DOMINADO", "f2": "CERTO"}
    # mais forte e mais curta: escolha
    assert d(item("a", "F1", ef(44, 2, 0, 600)), item("b", "F2", ef(44, 3, 0, 300))) == {"f1": "CERTO", "f2": "CERTO"}


def test_o_que_absolve():
    assert d(CURA9, item("b", "Cara", ef(17, 27, tempo=1), preco=300))["cura"] == "CERTO"
    assert d(CURA9, item("b", "Tardia", ef(17, 27, tempo=1), momento=20))["cura"] == "CERTO"
    assert d(CURA9, item("b", "Proibida", ef(17, 27, tempo=1), uso=0x40))["cura"] == "CERTO"
    assert d(CURA9, item("b", "Bebida", ef(17, 27, tempo=1), ef(94, 35, tempo=1)))["cura"] == "CERTO"  # prejuizo que o programa nao conhece


def test_fixar_atributo_nao_e_vantagem():
    violeta = item("b", "Violeta", ef(44, 25, 1), ef(15, 3, 1))
    assert d(item("a", "Forca", ef(44, 18, 1)), violeta)["forca"] == "CERTO"
    assert d(item("a", "Forca", ef(44, 18, 1)), item("b", "Outra", ef(44, 25, 1), ef(15, 2, 0)))["forca"] == "DOMINADO"


def test_igual_quebrado_vista_e_vazio():
    assert d(CURA9, item("b", "Outra Cura", ef(17, 9, tempo=1))) == {"cura": "IGUAL", "outra cura": "IGUAL"}
    assert d(item("a", "Magia", ef(146, 1, 0, res="NADA")), existe=lambda r, t: False) == {"magia": "QUEBRADO"}
    assert d(item("a", "Tinta", ef(7))) == {"tinta": "SO VISTA"}
    assert d(item("a", "Agua")) == {"agua": "SEM EFEITO"}
    assert d(item("a", "Carta", tipo="pergaminho")) == {"carta": "SO VISTA"}


def test_so_e_defeito_se_todas_as_copias_forem():
    r = u.julgar([item("a", "Cura", ef(146, 1, 0, res="NADA")), item("b", "Cura", ef(17, 9))], lambda r, t: False)["cura"]
    assert r["decisao"] == "CERTO" and r["misto"]


def test_logro_e_o_nome_de_quem_cura_sem_curar():
    r = d(CURA9, item("x", "Cura", ef(94, 100, tempo=1)))
    assert r == {"cura (x)": "LOGRO", "cura": "CERTO"}
    assert "LOGRO" not in d(CURA9, item("x", "Cura", ef(17, 8, tempo=1), ef(94, 5))).values()
