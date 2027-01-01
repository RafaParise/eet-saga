from funcao import vagas_de_item

def efeito(op, valor, bits):
    """Cria um efeito de 48 bytes: op (H), padding (H), valor (i), bits (I), resto zeros."""
    e = bytearray(48)
    e[0:2] = op.to_bytes(2, "little")
    e[2:4] = (0).to_bytes(2, "little")
    e[4:8] = valor.to_bytes(4, "little", signed=True)
    e[8:12] = bits.to_bytes(4, "little")
    return e

def item(eo, primeiro, quantos, *efeitos):
    """Cria o bloco do item com header em 0x6A e efeitos a partir de eo."""
    d = bytearray(500)
    d[0x6A:0x6A+8] = eo.to_bytes(4, "little") + primeiro.to_bytes(2, "little") + quantos.to_bytes(2, "little")
    for i, eff in enumerate(efeitos):
        d[eo + 48 * i : eo + 48 * i + 48] = eff
    return d

# Caso comum: um efeito 42 com valor=2, bits para círculos 1 e 3 (bits 0 e 2 = 0b101 = 5)
assert vagas_de_item(item(128, 0, 1, efeito(42, 2, 5))) == {1: 2, 3: 2}

# Lista vazia: quantos = 0
assert vagas_de_item(item(128, 0, 0)) == {}

# Sem efeito 42: op = 43
assert vagas_de_item(item(128, 0, 1, efeito(43, 2, 5))) == {}

# Efeito 42 mas valor = 0 (não adiciona)
assert vagas_de_item(item(128, 0, 1, efeito(42, 0, 5))) == {}

# Efeito 42 mas valor < 0 (não adiciona)
assert vagas_de_item(item(128, 0, 1, efeito(42, -1, 5))) == {}

# Múltiplos efeitos 42, círculos diferentes
assert vagas_de_item(item(128, 0, 2, efeito(42, 1, 1), efeito(42, 3, 2))) == {1: 1, 2: 3}

# Todos os 9 círculos (bits 0-8 = 0x1FF = 511)
assert vagas_de_item(item(128, 0, 1, efeito(42, 1, 511))) == {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1}

# primeiro > 0 (pula efeitos iniciais)
assert vagas_de_item(item(128, 1, 1, efeito(42, 99, 1), efeito(42, 5, 1))) == {1: 5}

# Múltiplos bits no mesmo efeito (círculos 1, 2, 4 = bits 0, 1, 3 = 0b1011 = 11)
assert vagas_de_item(item(128, 0, 1, efeito(42, 3, 11))) == {1: 3, 2: 3, 4: 3}

# Limite: valor = 1 (mínimo positivo)
assert vagas_de_item(item(128, 0, 1, efeito(42, 1, 1))) == {1: 1}

# Efeito 42 com bits=0 (nenhum círculo)
assert vagas_de_item(item(128, 0, 1, efeito(42, 5, 0))) == {}

# Dois efeitos 42 no mesmo círculo (soma)
assert vagas_de_item(item(128, 0, 2, efeito(42, 2, 1), efeito(42, 3, 1))) == {1: 5}

print("CERTO")
