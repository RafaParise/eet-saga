from funcao import vestidor


class MockNovo:
    def __init__(self, data_map):
        self.data_map = data_map
        self.calls = []

    def ler(self, n, tipo):
        self.calls.append((n, tipo))
        return self.data_map.get(n, b"")


def test_valido_comum():
    """Caso comum: ITM válido com valores típicos."""
    data = b"ITM " + b"\x00" * 20  # até offset 0x18
    data += (0x12345678).to_bytes(4, "little")  # flags em 0x18
    data += b"\x00" * 2  # padding para 0x1E
    data += (0x9ABCDEF0).to_bytes(4, "little")  # nao_usa em 0x1E
    data += b"\x00" * 22  # padding para 0x38
    data += (0x0042).to_bytes(2, "little")      # pilha em 0x38

    novo = MockNovo({"item1": data})
    de_vestir = vestidor(novo)

    r = de_vestir("item1")
    assert r == {"flags": 0x12345678, "nao_usa": 0x9ABCDEF0, "pilha": 0x0042}
    assert novo.calls == [("item1", "itm")]


def test_cache_segunda_chamada():
    """Segunda chamada usa cache, não chama novo.ler de novo."""
    data = b"ITM " + b"\x00" * 20
    data += (1).to_bytes(4, "little")
    data += b"\x00" * 2
    data += (2).to_bytes(4, "little")
    data += b"\x00" * 22
    data += (3).to_bytes(2, "little")

    novo = MockNovo({"item1": data})
    de_vestir = vestidor(novo)

    r1 = de_vestir("item1")
    r2 = de_vestir("item1")
    assert r1 == r2 == {"flags": 1, "nao_usa": 2, "pilha": 3}
    assert len(novo.calls) == 1


def test_invalido_sem_magic():
    """Arquivo que não começa com 'ITM ' devolve None."""
    data = b"XXXX" + b"\x00" * 100
    novo = MockNovo({"item1": data})
    de_vestir = vestidor(novo)

    assert de_vestir("item1") is None


def make_itm(flags=1, nao_usa=1, pilha=1):
    """Helper para criar dados ITM válidos."""
    data = b"ITM " + b"\x00" * 20
    data += flags.to_bytes(4, "little")
    data += b"\x00" * 2
    data += nao_usa.to_bytes(4, "little")
    data += b"\x00" * 22
    data += pilha.to_bytes(2, "little")
    return data


def test_vazio():
    """Dados vazios devolvem None."""
    novo = MockNovo({"item1": b""})
    de_vestir = vestidor(novo)

    assert de_vestir("item1") is None


def test_curto_demais():
    """Dados menores que 4 bytes devolvem None."""
    novo = MockNovo({"item1": b"ITM"})
    de_vestir = vestidor(novo)

    assert de_vestir("item1") is None


def test_limite_flags_zero():
    """flags = 0 (limite inferior)."""
    novo = MockNovo({"item1": make_itm(flags=0)})
    de_vestir = vestidor(novo)

    assert de_vestir("item1")["flags"] == 0


def test_limite_flags_max():
    """flags = 0xFFFFFFFF (limite superior uint32)."""
    novo = MockNovo({"item1": make_itm(flags=0xFFFFFFFF)})
    de_vestir = vestidor(novo)

    assert de_vestir("item1")["flags"] == 0xFFFFFFFF


def test_limite_nao_usa_zero():
    """nao_usa = 0."""
    novo = MockNovo({"item1": make_itm(nao_usa=0)})
    de_vestir = vestidor(novo)

    assert de_vestir("item1")["nao_usa"] == 0


def test_limite_nao_usa_max():
    """nao_usa = 0xFFFFFFFF."""
    novo = MockNovo({"item1": make_itm(nao_usa=0xFFFFFFFF)})
    de_vestir = vestidor(novo)

    assert de_vestir("item1")["nao_usa"] == 0xFFFFFFFF


def test_limite_pilha_zero():
    """pilha = 0 (limite inferior uint16)."""
    novo = MockNovo({"item1": make_itm(pilha=0)})
    de_vestir = vestidor(novo)

    assert de_vestir("item1")["pilha"] == 0


def test_limite_pilha_max():
    """pilha = 0xFFFF (limite superior uint16)."""
    novo = MockNovo({"item1": make_itm(pilha=0xFFFF)})
    de_vestir = vestidor(novo)

    assert de_vestir("item1")["pilha"] == 0xFFFF


def test_itens_diferentes():
    """Dois itens diferentes: cada um lê seu próprio dado."""
    novo = MockNovo({"itemA": make_itm(10, 20, 30), "itemB": make_itm(100, 200, 300)})
    de_vestir = vestidor(novo)

    assert de_vestir("itemA") == {"flags": 10, "nao_usa": 20, "pilha": 30}
    assert de_vestir("itemB") == {"flags": 100, "nao_usa": 200, "pilha": 300}
    assert len(novo.calls) == 2


def test_item_inexistente():
    """Item que não existe no mapa devolve None (ler devolve vazio)."""
    novo = MockNovo({})
    de_vestir = vestidor(novo)

    assert de_vestir("nao_existe") is None


# Executar todos os testes
test_valido_comum()
test_cache_segunda_chamada()
test_invalido_sem_magic()
test_vazio()
test_curto_demais()
test_limite_flags_zero()
test_limite_flags_max()
test_limite_nao_usa_zero()
test_limite_nao_usa_max()
test_limite_pilha_zero()
test_limite_pilha_max()
test_itens_diferentes()
test_item_inexistente()

print("CERTO")
