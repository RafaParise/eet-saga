from funcao import pericias


def make_cre(eo, en, flag_0x33, effects):
    """Monta CRE mínimo: header até 0x2C4 + efeitos."""
    cre = bytearray(0x2C4 + 8)
    cre[0x33] = flag_0x33
    cre[0x2C4:0x2C4+4] = eo.to_bytes(4, "little")
    cre[0x2C8:0x2C8+4] = en.to_bytes(4, "little")
    for i, (op, n, qual) in enumerate(effects):
        if flag_0x33:
            p = eo + 264 * i
            if len(cre) < p + 0x1C:
                cre.extend(b"\x00" * (p + 0x1C - len(cre)))
            cre[p+8:p+12] = op.to_bytes(4, "little")
            cre[p+0x14:p+0x18] = n.to_bytes(4, "little", signed=True)
            cre[p+0x18:p+0x1C] = qual.to_bytes(4, "little", signed=True)
        else:
            p = eo + 48 * i
            if len(cre) < p + 0xC:
                cre.extend(b"\x00" * (p + 0xC - len(cre)))
            cre[p:p+2] = op.to_bytes(2, "little")
            cre[p+4:p+8] = n.to_bytes(4, "little", signed=True)
            cre[p+8:p+12] = qual.to_bytes(4, "little", signed=True)
    return bytes(cre)


# Caso comum: duas perícias (opcode 233) com valores > 0
cre1 = make_cre(0x300, 3, 0, [(233, 5, 10), (123, 9, 99), (233, 3, 20)])
assert pericias(cre1) == {10: 5, 20: 3}

# Lista vazia (en=0)
cre2 = make_cre(0x300, 0, 0, [])
assert pericias(cre2) == {}

# Flag 0x33 verdadeira (estrutura 264 bytes)
cre3 = make_cre(0x300, 2, 1, [(233, 7, 30), (233, 0, 40)])
assert pericias(cre3) == {30: 7}

# Limite: opcode exato 233 (deve pegar), 232 e 234 (não pegam)
cre4 = make_cre(0x300, 3, 0, [(232, 1, 1), (233, 2, 2), (234, 3, 3)])
assert pericias(cre4) == {2: 2}

# Valor n = 0 é filtrado no final
cre5 = make_cre(0x300, 2, 0, [(233, 0, 5), (233, 1, 6)])
assert pericias(cre5) == {6: 1}

# Múltiplos efeitos mesma perícia: último vence (dict sobrescreve)
cre6 = make_cre(0x300, 2, 0, [(233, 1, 7), (233, 9, 7)])
assert pericias(cre6) == {7: 9}

# Efeito com n negativo (não é filtrado, só n==0 é)
cre7 = make_cre(0x300, 1, 0, [(233, -1, 8)])
assert pericias(cre7) == {8: -1}

# Flag 0x33 = 0 (estrutura 48 bytes) - caminho else
cre8 = make_cre(0x300, 1, 0, [(233, 4, 9)])
assert pericias(cre8) == {9: 4}

# Flag 0x33 = 1 (estrutura 264 bytes) - caminho if
cre9 = make_cre(0x300, 1, 1, [(233, 6, 11)])
assert pericias(cre9) == {11: 6}

# Efeito opcode 233 com qual = 0 (chave 0 no dict)
cre10 = make_cre(0x300, 1, 0, [(233, 2, 0)])
assert pericias(cre10) == {0: 2}

print("CERTO")
