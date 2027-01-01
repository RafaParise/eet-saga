from funcao import preco_certo


class FonteMock:
    def __init__(self, valores):
        self.valores = valores
        self.chamadas = []

    def sai(self, nome, base, mx, soma, descanso):
        self.chamadas.append((nome, base, mx, soma, descanso))
        return self.valores.get((nome, base, mx, soma, descanso), (1, 100))


def test_lista_vazia():
    fonte = FonteMock({})
    assert preco_certo(fonte, [], [1, 2, 3], False) == 1.0
    assert preco_certo(fonte, [], [1, 2, 3], True) == 1.0


def test_sem_correspondencia_descanso():
    fonte = FonteMock({})
    feitos = [("outro", ("nomes", [1], 1, 1), ("nomes", [1], 1, 1))]
    assert preco_certo(fonte, feitos, [1, 2], False) == 1.0
    assert preco_certo(fonte, feitos, [1, 2], True) == 1.0


def test_caso_comum_sem_descanso():
    fonte = FonteMock({
        ("a", 1, 10, 5, False): (2, 200),
        ("b", 1, 10, 5, False): (3, 300),
    })
    feitos = [
        ("(descanso)", ("a", [1], 1, 10), ("b", [1], 1, 10)),
        ("outro", ("a", [1], 1, 10), ("b", [1], 1, 10)),
    ]
    resultado = preco_certo(fonte, feitos, [5], False)
    assert resultado in (0.12, 0.16, 0.22, 0.3, 0.4, 0.54, 0.73, 1.0)


def test_caso_comum_com_descanso():
    fonte = FonteMock({
        ("a", 1, 10, 5, True): (2, 200),
        ("b", 1, 10, 5, True): (3, 300),
    })
    feitos = [
        ("(descanso)", ("a", [1], 1, 10), ("b", [1], 1, 10)),
    ]
    resultado = preco_certo(fonte, feitos, [5], True)
    assert resultado in (0.12, 0.16, 0.22, 0.3, 0.4, 0.54, 0.73, 1.0)


def test_limite_preco_minimo():
    fonte = FonteMock({
        ("a", 1, 10, 1, False): (1, 1),
        ("b", 1, 10, 1, False): (1, 1000),
    })
    feitos = [("outro", ("a", [1], 1, 10), ("b", [1], 1, 10))]
    resultado = preco_certo(fonte, feitos, [1], False)
    assert resultado == 0.12


def test_limite_preco_maximo():
    fonte = FonteMock({
        ("a", 1, 10, 100, False): (1, 10000),
        ("b", 1, 10, 100, False): (1, 10000),
    })
    feitos = [("(descanso)", ("a", [1], 1, 10), ("b", [1], 1, 10))]
    resultado = preco_certo(fonte, feitos, [100], False)
    assert resultado == 1.0


def test_multiplas_somas():
    fonte = FonteMock({
        ("a", 1, 10, 1, False): (1, 10),
        ("b", 1, 10, 1, False): (1, 10),
        ("a", 1, 10, 10, False): (1, 100),
        ("b", 1, 10, 10, False): (1, 100),
    })
    feitos = [("(descanso)", ("a", [1], 1, 10), ("b", [1], 1, 10))]
    resultado = preco_certo(fonte, feitos, [1, 10], False)
    assert resultado in (0.12, 0.16, 0.22, 0.3, 0.4, 0.54, 0.73, 1.0)


def test_somas_vazia():
    fonte = FonteMock({})
    feitos = [("outro", ("a", [1], 1, 10), ("b", [1], 1, 10))]
    try:
        preco_certo(fonte, feitos, [], False)
    except ZeroDivisionError:
        return
    assert False, "Deveria ter levantado ZeroDivisionError"


test_lista_vazia()
test_sem_correspondencia_descanso()
test_caso_comum_sem_descanso()
test_caso_comum_com_descanso()
test_limite_preco_minimo()
test_limite_preco_maximo()
test_multiplas_somas()
test_somas_vazia()

print("CERTO")
