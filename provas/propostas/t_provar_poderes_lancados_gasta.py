from funcao import gasta


class MockJ:
    def __init__(self, forma_returns, chama_return):
        self._forma_returns = list(forma_returns)
        self._chama_return = chama_return
        self.forma_calls = []
        self.chama_calls = []

    def forma(self, spl, nivel):
        self.forma_calls.append((spl, nivel))
        return self._forma_returns.pop(0) if self._forma_returns else (None, None, [])

    def chama(self, nome):
        self.chama_calls.append(nome)
        return self._chama_return


# Caso comum: opcode 248, chama retorna spell com efeito 321/9
# Primeira forma: retorna lista com opcode 248
# Segunda forma (via c[2]): retorna lista com efeito 321/9
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf8\x00" + b"\x00" * 18 + b"spell1\0\0"]),
        (None, None, [(321).to_bytes(2, "little") + (9).to_bytes(1, "little")])
    ],
    chama_return=(None, None, "spell_id_1")
)
assert gasta(j, "spl", 1) is True

# Opcode 249 (limite superior do if)
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf9\x00" + b"\x00" * 18 + b"spell2\0\0"]),
        (None, None, [(321).to_bytes(2, "little") + (9).to_bytes(1, "little")])
    ],
    chama_return=(None, None, "spell_id_2")
)
assert gasta(j, "spl", 1) is True

# Opcode 247 (um a menos: nao entra no if)
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf7\x00" + b"\x00" * 18 + b"spell3\0\0"]),
    ],
    chama_return=(None, None, "spell_id_3")
)
assert gasta(j, "spl", 1) is False

# Opcode 250 (um a mais: nao entra no if)
j = MockJ(
    forma_returns=[
        (None, None, [b"\xfa\x00" + b"\x00" * 18 + b"spell4\0\0"]),
    ],
    chama_return=(None, None, "spell_id_4")
)
assert gasta(j, "spl", 1) is False

# Lista vazia em j.forma[2]
j = MockJ(forma_returns=[(None, None, [])], chama_return=None)
assert gasta(j, "spl", 1) is False

# Texto vazio no split (bytes 20-28 sao so \0)
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf8\x00" + b"\x00" * 18 + b"\0\0\0\0\0\0\0\0"]),
    ],
    chama_return=(None, None, "spell_id_5")
)
assert gasta(j, "spl", 1) is False

# j.chama retorna None (falso)
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf8\x00" + b"\x00" * 18 + b"spell5\0\0"]),
    ],
    chama_return=None
)
assert gasta(j, "spl", 1) is False

# j.chama retorna tupla mas forma(c[2], nivel) retorna lista vazia em [2]
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf8\x00" + b"\x00" * 18 + b"spell6\0\0"]),
        (None, None, [])
    ],
    chama_return=(None, None, "spell_id_6")
)
assert gasta(j, "spl", 1) is False

# Efeito 321 mas target 8 (um a menos)
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf8\x00" + b"\x00" * 18 + b"spell7\0\0"]),
        (None, None, [(321).to_bytes(2, "little") + (8).to_bytes(1, "little")])
    ],
    chama_return=(None, None, "spell_id_7")
)
assert gasta(j, "spl", 1) is False

# Efeito 321 mas target 10 (um a mais)
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf8\x00" + b"\x00" * 18 + b"spell8\0\0"]),
        (None, None, [(321).to_bytes(2, "little") + (10).to_bytes(1, "little")])
    ],
    chama_return=(None, None, "spell_id_8")
)
assert gasta(j, "spl", 1) is False

# Efeito 320 (um a menos) com target 9
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf8\x00" + b"\x00" * 18 + b"spell9\0\0"]),
        (None, None, [(320).to_bytes(2, "little") + (9).to_bytes(1, "little")])
    ],
    chama_return=(None, None, "spell_id_9")
)
assert gasta(j, "spl", 1) is False

# Efeito 322 (um a mais) com target 9
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf8\x00" + b"\x00" * 18 + b"spell10\0\0"]),
        (None, None, [(322).to_bytes(2, "little") + (9).to_bytes(1, "little")])
    ],
    chama_return=(None, None, "spell_id_10")
)
assert gasta(j, "spl", 1) is False

# Multiplos efeitos: so um tem 321/9
j = MockJ(
    forma_returns=[
        (None, None, [b"\xf8\x00" + b"\x00" * 18 + b"spell11\0\0"]),
        (None, None, [
            (320).to_bytes(2, "little") + (9).to_bytes(1, "little"),
            (321).to_bytes(2, "little") + (9).to_bytes(1, "little"),
            (322).to_bytes(2, "little") + (9).to_bytes(1, "little")
        ])
    ],
    chama_return=(None, None, "spell_id_11")
)
assert gasta(j, "spl", 1) is True

# Multiplos itens em j.forma[2]: so o segundo tem opcode 248
j = MockJ(
    forma_returns=[
        (None, None, [
            b"\xf7\x00" + b"\x00" * 18 + b"spell12\0\0",
            b"\xf8\x00" + b"\x00" * 18 + b"spell13\0\0"
        ]),
        (None, None, [(321).to_bytes(2, "little") + (9).to_bytes(1, "little")])
    ],
    chama_return=(None, None, "spell_id_13")
)
assert gasta(j, "spl", 1) is True

print("CERTO")
