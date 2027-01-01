from funcao import veste

# ficha base: 800 bytes, vagas=10 no offset 0x2B8
base = bytearray(800)
base[0x2B8:0x2BC] = (10).to_bytes(4, "little")

# caso comum: 2 itens em vagas válidas
ficha = veste(base, [("espada", 0), ("escudo", 1)])
assert len(ficha) == 800 + 2 * 20  # 2 itens * 20 bytes cada
# função escreve o tamanho ORIGINAL (800) antes de append; confere isso
assert ficha[0x2BC:0x2BC+8] == (800).to_bytes(4, "little") + (2).to_bytes(4, "little")
assert ficha[10 + 2 * 0:10 + 2 * 0 + 2] == (0).to_bytes(2, "little")
assert ficha[10 + 2 * 1:10 + 2 * 1 + 2] == (1).to_bytes(2, "little")

# lista vazia
ficha = veste(base, [])
assert len(ficha) == 800
assert ficha[0x2BC:0x2BC+8] == (800).to_bytes(4, "little") + (0).to_bytes(4, "little")

# nome vazio (string vazia)
ficha = veste(base, [("", 0)])
assert ficha[800:808] == b"\x00" * 8

# limite: vaga = 0 (primeira)
ficha = veste(base, [("a", 0)])
assert ficha[10 + 0:10 + 2] == (0).to_bytes(2, "little")

# limite: vaga = 9 (última válida, vagas=10)
ficha = veste(base, [("a", 9)])
assert ficha[10 + 18:10 + 20] == (0).to_bytes(2, "little")

# limite: vaga = 10 (fora do range, igual a vagas)
ficha = veste(base, [("a", 10)])
assert ficha[10 + 20:10 + 22] == (0).to_bytes(2, "little")

# limite: vaga = -1 (negativa)
ficha = veste(base, [("a", -1)])
assert ficha[10 - 2:10] == (0).to_bytes(2, "little")

# nome com 8 chars (exato)
ficha = veste(base, [("12345678", 0)])
assert ficha[800:808] == b"12345678"

# nome com 9 chars (trunca para 8)
ficha = veste(base, [("123456789", 0)])
assert ficha[800:808] == b"12345678"

# vários itens: índices sequenciais
ficha = veste(base, [("a", 0), ("b", 1), ("c", 2)])
assert ficha[10 + 0:10 + 2] == (0).to_bytes(2, "little")
assert ficha[10 + 2:10 + 4] == (1).to_bytes(2, "little")
assert ficha[10 + 4:10 + 6] == (2).to_bytes(2, "little")

# empunha primeira arma: dois shorts 0,0 no final da tabela de vagas
ficha = veste(base, [("x", 0)])
assert ficha[10 + 76:10 + 80] == b"\x00\x00\x00\x00"

# offset 0x2B8 lido corretamente (vagas=10)
ficha = veste(base, [("a", 0)])
assert ficha[10:12] == (0).to_bytes(2, "little")

# offset 0x2BC escrito corretamente (2 uint32)
ficha = veste(base, [("a", 0)])
assert ficha[0x2BC:0x2BC+4] == (800).to_bytes(4, "little")
assert ficha[0x2BC+4:0x2BC+8] == (1).to_bytes(4, "little")

# cada item adiciona exatamente 20 bytes (8sHHHHI)
ficha1 = veste(base, [("a", 0)])
ficha2 = veste(base, [("a", 0), ("b", 1)])
assert len(ficha2) - len(ficha1) == 20

# struct.pack usa little-endian para o índice (h)
ficha = veste(base, [("a", 0)])
assert ficha[10:12] == (0).to_bytes(2, "little")
ficha = veste(base, [("a", 1)])
assert ficha[12:14] == (0).to_bytes(2, "little")

# os 5 valores fixos no pack: 0, 1, 1, 1, 1 (HHHHI)
ficha = veste(base, [("teste", 0)])
# bytes 8-10: primeiro H = 0
assert ficha[808:810] == (0).to_bytes(2, "little")
# bytes 10-12: segundo H = 1
assert ficha[810:812] == (1).to_bytes(2, "little")
# bytes 12-14: terceiro H = 1
assert ficha[812:814] == (1).to_bytes(2, "little")
# bytes 14-16: quarto H = 1
assert ficha[814:816] == (1).to_bytes(2, "little")
# bytes 16-20: I = 1
assert ficha[816:820] == (1).to_bytes(4, "little")

# vaga negativa escreve antes do início da tabela (underflow)
ficha = veste(base, [("a", -1)])
assert ficha[8:10] == (0).to_bytes(2, "little")

print("CERTO")
