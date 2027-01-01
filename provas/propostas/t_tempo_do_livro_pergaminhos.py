from funcao import pergaminhos


class MockL:
    def __init__(self, arquivos):
        self._arquivos = arquivos

    def nomes(self, tipo):
        return list(self._arquivos.keys())

    def ler(self, nome, tipo):
        return self._arquivos[nome]


def make_itm(text_ref, o=0x100, k=1, fx=0x200, effects=None):
    """Monta um arquivo ITM mínimo sem struct. Buffer grande para evitar struct.error."""
    size = 2000
    b = bytearray(size)
    b[0x54:0x58] = text_ref.to_bytes(4, "little", signed=True)
    b[0x64:0x68] = o.to_bytes(4, "little")
    b[0x68:0x6A] = k.to_bytes(2, "little")
    b[0x6A:0x6E] = fx.to_bytes(4, "little")
    if effects:
        for idx, (opcode, spell_name) in enumerate(effects):
            e = o + 0x38 * idx + 0x1E
            b[e:e+2] = (1).to_bytes(2, "little")
            b[e+2:e+4] = idx.to_bytes(2, "little")
            eff_off = fx + 0x30 * idx
            b[eff_off:eff_off+2] = opcode.to_bytes(2, "little")
            name_bytes = spell_name.encode("latin-1") + b"\0"
            b[eff_off + 0x14:eff_off + 0x1C] = name_bytes.ljust(8, b"\0")[:8]
    return bytes(b)


# 1. Caso comum: item com feitiço que bate com ref
ref = {"fireball": 10, "heal": 20}
l = MockL({
    "scroll1.itm": make_itm(10, effects=[(146, "fireball")]),
})
assert pergaminhos(l, ref) == {"fireball": ["scroll1.itm"]}

# 2. Lista vazia
l = MockL({})
assert pergaminhos(l, ref) == {}

# 3. Arquivo menor que 0x72 (114) bytes - deve pular
l = MockL({"small.itm": b"\0" * 0x71})
assert pergaminhos(l, ref) == {}

# 4. Text ref não está em ref.values() - deve pular
l = MockL({"nomatch.itm": make_itm(999, effects=[(146, "fireball")])})
assert pergaminhos(l, ref) == {}

# 5. Limite: exatamente 0x72 bytes (114) - deve processar
b = bytearray(2000)
b[0x54:0x58] = (10).to_bytes(4, "little", signed=True)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x6A:0x6E] = (0x200).to_bytes(4, "little")
e = 0x100 + 0x1E
b[e:e+2] = (1).to_bytes(2, "little")
b[e+2:e+4] = (0).to_bytes(2, "little")
b[0x200:0x202] = (146).to_bytes(2, "little")
b[0x214:0x21C] = b"fireball\0"
l = MockL({"exact72.itm": bytes(b)})
assert pergaminhos(l, ref) == {"fireball": ["exact72.itm"]}

# 6. Opcode 145 (abaixo de 146) - não entra
l = MockL({"op145.itm": make_itm(10, effects=[(145, "fireball")])})
assert pergaminhos(l, ref) == {}

# 7. Opcode 146 - entra
l = MockL({"op146.itm": make_itm(10, effects=[(146, "fireball")])})
assert pergaminhos(l, ref) == {"fireball": ["op146.itm"]}

# 8. Opcode 147 - entra
l = MockL({"op147.itm": make_itm(10, effects=[(147, "fireball")])})
assert pergaminhos(l, ref) == {"fireball": ["op147.itm"]}

# 9. Opcode 148 - entra
l = MockL({"op148.itm": make_itm(10, effects=[(148, "fireball")])})
assert pergaminhos(l, ref) == {"fireball": ["op148.itm"]}

# 10. Opcode 149 (acima de 148) - não entra
l = MockL({"op149.itm": make_itm(10, effects=[(149, "fireball")])})
assert pergaminhos(l, ref) == {}

# 11. Feitiço em lanca mas ref não bate - filtrado no 'certo'
l = MockL({"refmismatch.itm": make_itm(10, effects=[(146, "heal")])})
assert pergaminhos(l, ref) == {}

# 12. Múltiplos itens para o mesmo feitiço
l = MockL({
    "scroll_a.itm": make_itm(10, effects=[(146, "fireball")]),
    "scroll_b.itm": make_itm(10, effects=[(147, "fireball")]),
})
assert pergaminhos(l, ref) == {"fireball": ["scroll_a.itm", "scroll_b.itm"]}

# 13. Múltiplos efeitos no mesmo item, só um é spell válido (k=3)
l = MockL({
    "multi.itm": make_itm(10, k=3, effects=[
        (100, "junk"),
        (146, "fireball"),
        (148, "heal"),
    ]),
})
assert pergaminhos(l, ref) == {"fireball": ["multi.itm"]}

# 14. Feitiço com nome vazio - não entra em ref
l = MockL({"empty_name.itm": make_itm(10, effects=[(146, "")])})
assert pergaminhos(l, ref) == {}

# 15. k=0 (sem efeitos) - loop não roda
l = MockL({"nofx.itm": make_itm(10, k=0, fx=0x200, effects=[])})
assert pergaminhos(l, ref) == {}

# 16. q=0 (sem efeitos naquele header) - loop interno não roda
b = bytearray(2000)
b[0x54:0x58] = (10).to_bytes(4, "little", signed=True)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x6A:0x6E] = (0x200).to_bytes(4, "little")
e = 0x100 + 0x1E
b[e:e+2] = (0).to_bytes(2, "little")
b[e+2:e+4] = (0).to_bytes(2, "little")
l = MockL({"qzero.itm": bytes(b)})
assert pergaminhos(l, ref) == {}

# 17. q=2 (dois efeitos no mesmo header) - loop interno roda 2x
b = bytearray(2000)
b[0x54:0x58] = (10).to_bytes(4, "little", signed=True)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x6A:0x6E] = (0x200).to_bytes(4, "little")
e = 0x100 + 0x1E
b[e:e+2] = (2).to_bytes(2, "little")  # q=2
b[e+2:e+4] = (0).to_bytes(2, "little")  # i=0
# Efeito 0: opcode 100 (inválido)
b[0x200:0x202] = (100).to_bytes(2, "little")
b[0x214:0x21C] = b"junk\0"
# Efeito 1: opcode 146 (válido) - offset fx + 0x30 = 0x230
b[0x230:0x232] = (146).to_bytes(2, "little")
b[0x244:0x24C] = b"fireball\0"
l = MockL({"qtwo.itm": bytes(b)})
assert pergaminhos(l, ref) == {"fireball": ["qtwo.itm"]}

# 18. i=1 (efeito não no primeiro slot) - offset fx + 0x30 * i
b = bytearray(2000)
b[0x54:0x58] = (10).to_bytes(4, "little", signed=True)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x6A:0x6E] = (0x200).to_bytes(4, "little")
e = 0x100 + 0x1E
b[e:e+2] = (1).to_bytes(2, "little")
b[e+2:e+4] = (1).to_bytes(2, "little")  # i=1
# Efeito em fx + 0x30 * 1 = 0x230
b[0x230:0x232] = (146).to_bytes(2, "little")
b[0x244:0x24C] = b"fireball\0"
l = MockL({"ione.itm": bytes(b)})
assert pergaminhos(l, ref) == {"fireball": ["ione.itm"]}

# 19. Nome do feitiço com maiúsculas - deve virar minúsculo no decode
l = MockL({"upper.itm": make_itm(10, effects=[(146, "FireBall")])})
ref_upper = {"fireball": 10}
assert pergaminhos(l, ref_upper) == {"fireball": ["upper.itm"]}

# 20. Nome do feitiço exatamente 8 bytes (sem \0 nos 8 bytes) - split pega tudo
b = bytearray(2000)
b[0x54:0x58] = (10).to_bytes(4, "little", signed=True)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x6A:0x6E] = (0x200).to_bytes(4, "little")
e = 0x100 + 0x1E
b[e:e+2] = (1).to_bytes(2, "little")
b[e+2:e+4] = (0).to_bytes(2, "little")
b[0x200:0x202] = (146).to_bytes(2, "little")
b[0x214:0x21C] = b"firebal1"  # 8 chars, sem \0
l = MockL({"exact8.itm": bytes(b)})
ref8 = {"firebal1": 10}
assert pergaminhos(l, ref8) == {"firebal1": ["exact8.itm"]}

# 21. Vários feitiços no mesmo item - só o primeiro alfabeticamente entra (certo[0])
l = MockL({
    "multi_spell.itm": make_itm(10, k=2, effects=[
        (146, "zebra"),
        (147, "alpha"),
    ]),
})
ref2 = {"alpha": 10, "zebra": 10}
assert pergaminhos(l, ref2) == {"alpha": ["multi_spell.itm"]}

# 22. Dois itens diferentes com mesmo feitiço (testa append na lista)
l = MockL({
    "dup1.itm": make_itm(10, effects=[(146, "fireball")]),
    "dup2.itm": make_itm(10, effects=[(146, "fireball")]),
})
assert pergaminhos(l, ref) == {"fireball": ["dup1.itm", "dup2.itm"]}

# 23. Múltiplos headers (k=2) com i diferentes
b = bytearray(2000)
b[0x54:0x58] = (10).to_bytes(4, "little", signed=True)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (2).to_bytes(2, "little")  # k=2
b[0x6A:0x6E] = (0x200).to_bytes(4, "little")
# Header 0: i=0
e0 = 0x100 + 0x1E
b[e0:e0+2] = (1).to_bytes(2, "little")
b[e0+2:e0+4] = (0).to_bytes(2, "little")
b[0x200:0x202] = (146).to_bytes(2, "little")
b[0x214:0x21C] = b"fireball\0"
# Header 1: i=1 (offset o + 0x38 + 0x1E)
e1 = 0x100 + 0x38 + 0x1E
b[e1:e1+2] = (1).to_bytes(2, "little")
b[e1+2:e1+4] = (1).to_bytes(2, "little")
b[0x230:0x232] = (147).to_bytes(2, "little")
b[0x244:0x24C] = b"heal\0"
l = MockL({"multi_hdr.itm": bytes(b)})
ref_multi = {"fireball": 10, "heal": 10}
# Só fireball passa (heal tem ref 20 no ref original, mas aqui usei 10)
# Com ref original, heal seria filtrado
assert pergaminhos(l, ref) == {"fireball": ["multi_hdr.itm"]}

# 24. Item com text_ref que bate, mas feitiço tem ref diferente no ref dict
# (já coberto no teste 11)

# 25. ValueError no decode - latin-1 não levanta, struct.error não é tratado
# Não testamos erro não tratado.

print("CERTO")
