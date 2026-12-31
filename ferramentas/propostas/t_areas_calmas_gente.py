from funcao import gente


class JogoMock:
    def __init__(self, criaturas):
        self.criaturas = criaturas

    def ler(self, nome, tipo):
        return self.criaturas.get(nome.lower())


def make_are(o, n, nomes):
    """Constrói bytes 'are' mínimos: offset 0x54=o (I), 0x58=n (H), entradas em o + 0x110*i com nome em +0x80."""
    # Cabeçalho mínimo até 0x5A
    base = bytearray(max(0x5A, o))
    base[0x54:0x58] = o.to_bytes(4, "little")
    base[0x58:0x5A] = n.to_bytes(2, "little")
    # Entradas a partir de o
    for i, nome in enumerate(nomes):
        entrada_inicio = o + 0x110 * i
        # Garante espaço
        if entrada_inicio + 0x110 > len(base):
            base.extend(b"\0" * (entrada_inicio + 0x110 - len(base)))
        nome_bytes = nome.encode("latin-1") + b"\0"
        base[entrada_inicio + 0x80:entrada_inicio + 0x80 + len(nome_bytes)] = nome_bytes
    return bytes(base)


# Caso comum: 3 criaturas, 2 hostis (>=200), 1 não
jogo = JogoMock({
    "goblin": bytes([0] * 0x270 + [200]),
    "orc": bytes([0] * 0x270 + [250]),
    "rat": bytes([0] * 0x270 + [100]),
})
are = make_are(0x5A, 3, ["goblin", "orc", "rat"])
assert gente(jogo, are) == (3, 2)

# Lista vazia (n=0)
jogo = JogoMock({})
are = make_are(0x5A, 0, [])
assert gente(jogo, are) == (0, 0)

# Limite exato: c[0x270] == 200 conta como hostil
jogo = JogoMock({"a": bytes([0] * 0x270 + [200])})
are = make_are(0x5A, 1, ["a"])
assert gente(jogo, are) == (1, 1)

# Um a menos: 199 NÃO conta
jogo = JogoMock({"b": bytes([0] * 0x270 + [199])})
are = make_are(0x5A, 1, ["b"])
assert gente(jogo, are) == (1, 0)

# Um a mais: 201 conta
jogo = JogoMock({"c": bytes([0] * 0x270 + [201])})
are = make_are(0x5A, 1, ["c"])
assert gente(jogo, are) == (1, 1)

# jogo.ler retorna None -> não conta (curto-circuito do `c and`)
jogo = JogoMock({"missing": None})
are = make_are(0x5A, 1, ["missing"])
assert gente(jogo, are) == (1, 0)

# Todas hostis
jogo = JogoMock({
    "x": bytes([0] * 0x270 + [200]),
    "y": bytes([0] * 0x270 + [250]),
})
are = make_are(0x5A, 2, ["x", "y"])
assert gente(jogo, are) == (2, 2)

# Nenhuma hostil
jogo = JogoMock({
    "x": bytes([0] * 0x270 + [100]),
    "y": bytes([0] * 0x270 + [50]),
})
are = make_are(0x5A, 2, ["x", "y"])
assert gente(jogo, are) == (2, 0)


print("CERTO")
