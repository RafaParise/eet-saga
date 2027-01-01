from funcao import tinge

# graus: cada cor em CORES precisa de índice 0..11 (primeiro laço usa i=0..11)
# segundo laço usa 2 + i%8, max 9 -> precisa índice 0..9
graus = {c: list(range(12)) for c in (30, 47, 57, 12, 23, 28, 2)}

# paleta mínima: 256 elementos (índices 0..255)
pal = [0] * 256

# caso comum
out = tinge(pal, graus)
assert len(out) == 256
assert out[4:16] == graus[30][:12]          # parte 0, índices 4..15
assert out[16:28] == graus[47][:12]         # parte 1
assert out[28:40] == graus[57][:12]         # parte 2
assert out[40:52] == graus[12][:12]         # parte 3
assert out[52:64] == graus[23][:12]         # parte 4
assert out[64:76] == graus[28][:12]         # parte 5
assert out[76:88] == graus[2][:12]          # parte 6

# segundo laço: i = 0x58 (88) -> parte = OITO[0] = 1 -> cor 47 -> graus[47][2+0]
assert out[88] == graus[47][2]
# i = 0x5F (95) -> (95-88)//8 = 0 -> parte 1 -> cor 47 -> graus[47][2+7]
assert out[95] == graus[47][9]
# i = 0x60 (96) -> (96-88)//8 = 1 -> parte 2 -> cor 57 -> graus[57][2+0]
assert out[96] == graus[57][2]
# i = 0x8F (143) -> (143-88)//8 = 6 -> parte 6 -> cor 2 -> graus[2][2+7]
assert out[143] == graus[2][9]

# limite i < 0x90 (144): i = 143 coberto acima; i = 144 -> else -> parte 4 -> cor 23
assert out[144] == graus[23][2]

# faixa 0xB0..0xB7 (176..183): parte = 3 -> cor 12
assert out[176] == graus[12][2]
assert out[183] == graus[12][9]

# fora da faixa 0xB0..0xB7 e i >= 0x90: parte = 4 -> cor 23
assert out[144] == graus[23][2]   # 144 = 0x90
assert out[175] == graus[23][2+7] # 175 = 0xAF
assert out[184] == graus[23][2]   # 184 = 0xB8
assert out[255] == graus[23][2+7] # 255 = 0xFF

# lista vazia -> IndexError no primeiro acesso pal[4]
try:
    tinge([], graus)
except IndexError:
    pass
else:
    assert False, "esperava IndexError com paleta vazia"

# graus sem chave necessária (falta cor 2) -> KeyError
graus_falta = {c: list(range(12)) for c in (30, 47, 57, 12, 23, 28)}
try:
    tinge(pal, graus_falta)
except KeyError:
    pass
else:
    assert False, "esperava KeyError com graus incompleto"

# graus com lista curta -> IndexError no graus[cor][11] (primeiro laço vai até i=11)
graus_curto = {c: [0]*10 for c in (30, 47, 57, 12, 23, 28, 2)}
try:
    tinge(pal, graus_curto)
except IndexError:
    pass
else:
    assert False, "esperava IndexError com graus curto"

print("CERTO")
