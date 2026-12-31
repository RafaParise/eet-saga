from funcao import promal


class MockJ:
    def __init__(self, data):
        self.data = data

    def t(self, name):
        return [None, self.data.get(name, {})]


def test_caso_comum_correto():
    correto = ["****"] + ["GA_SPCL213"] * 39
    j = MockJ({n: {"UVPROMAL": correto} for n in ("clabpa01", "clabpa02", "clabpa03", "clabpa04", "ohplhelm", "ohplilm", "ohplmyst")})
    assert promal(j) == []


def test_caso_comum_incorreto():
    correto = ["****"] + ["GA_SPCL213"] * 39
    errado = ["****"] + ["GA_SPCL213"] * 19 + ["ERRADO"] + ["GA_SPCL213"] * 19
    j = MockJ({
        "clabpa01": {"UVPROMAL": correto},
        "clabpa02": {"UVPROMAL": errado},
        "clabpa03": {"UVPROMAL": correto},
        "clabpa04": {"UVPROMAL": correto},
        "ohplhelm": {"UVPROMAL": correto},
        "ohplilm": {"UVPROMAL": correto},
        "ohplmyst": {"UVPROMAL": correto},
    })
    assert promal(j) == ["clabpa02: ['****', 'GA_SPCL213', 'GA_SPCL213']"]


def test_lista_vazia():
    j = MockJ({n: {} for n in ("clabpa01", "clabpa02", "clabpa03", "clabpa04", "ohplhelm", "ohplilm", "ohplmyst")})
    resultado = promal(j)
    assert len(resultado) == 7
    assert all(r.startswith(n + ": []") for n, r in zip(("clabpa01", "clabpa02", "clabpa03", "clabpa04", "ohplhelm", "ohplilm", "ohplmyst"), resultado))


def test_primeiro_nao_e_asteriscos():
    quase = ["XXXX"] + ["GA_SPCL213"] * 39
    j = MockJ({"clabpa01": {"UVPROMAL": quase}})
    for n in ("clabpa02", "clabpa03", "clabpa04", "ohplhelm", "ohplilm", "ohplmyst"):
        j.data[n] = {"UVPROMAL": ["****"] + ["GA_SPCL213"] * 39}
    assert promal(j) == ["clabpa01: ['XXXX', 'GA_SPCL213', 'GA_SPCL213']"]


def test_um_a_menos_no_segundo_bloco():
    curto = ["****"] + ["GA_SPCL213"] * 38
    j = MockJ({"clabpa01": {"UVPROMAL": curto}})
    for n in ("clabpa02", "clabpa03", "clabpa04", "ohplhelm", "ohplilm", "ohplmyst"):
        j.data[n] = {"UVPROMAL": ["****"] + ["GA_SPCL213"] * 39}
    assert promal(j) == ["clabpa01: ['****', 'GA_SPCL213', 'GA_SPCL213']"]


def test_um_a_mais_no_segundo_bloco():
    longo = ["****"] + ["GA_SPCL213"] * 40
    j = MockJ({"clabpa01": {"UVPROMAL": longo}})
    for n in ("clabpa02", "clabpa03", "clabpa04", "ohplhelm", "ohplilm", "ohplmyst"):
        j.data[n] = {"UVPROMAL": ["****"] + ["GA_SPCL213"] * 39}
    assert promal(j) == []


def test_valor_diferente_no_segundo_bloco():
    com_erro = ["****"] + ["GA_SPCL213"] * 10 + ["OUTRO"] + ["GA_SPCL213"] * 28
    j = MockJ({"clabpa01": {"UVPROMAL": com_erro}})
    for n in ("clabpa02", "clabpa03", "clabpa04", "ohplhelm", "ohplilm", "ohplmyst"):
        j.data[n] = {"UVPROMAL": ["****"] + ["GA_SPCL213"] * 39}
    assert promal(j) == ["clabpa01: ['****', 'GA_SPCL213', 'GA_SPCL213']"]


def test_tabela_faltando():
    j = MockJ({"clabpa01": {"UVPROMAL": ["****"] + ["GA_SPCL213"] * 39}})
    resultado = promal(j)
    assert len(resultado) == 6
    assert all(": []" in r for r in resultado)


test_caso_comum_correto()
test_caso_comum_incorreto()
test_lista_vazia()
test_primeiro_nao_e_asteriscos()
test_um_a_menos_no_segundo_bloco()
test_um_a_mais_no_segundo_bloco()
test_valor_diferente_no_segundo_bloco()
test_tabela_faltando()
print("CERTO")
