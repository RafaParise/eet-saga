from funcao import magia

# Caso comum: efeitos com dados, icone, lugar e alvo
r = magia([b"\x00" * 0x1E], icone="ICON01", lugar=4, alvo=5)
assert len(r) == 0x9A + 0x1E
assert r[:8] == b"SPL V1  "
assert r[0x08:0x0C] == (-1).to_bytes(4, "little", signed=True)
assert r[0x0C:0x10] == (-1).to_bytes(4, "little", signed=True)
assert r[0x50:0x54] == (-1).to_bytes(4, "little", signed=True)
assert r[0x54:0x58] == (-1).to_bytes(4, "little", signed=True)
assert r[0x1C:0x1E] == (4).to_bytes(2, "little")  # inata
assert r[0x34:0x38] == (1).to_bytes(4, "little")
assert r[0x64:0x6E] == (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x9A).to_bytes(4, "little")
assert r[0x72:0x76] == b"\x01\x04\x04\x00"
assert r[0x18:0x1C] == (0x2004000).to_bytes(4, "little")  # marcas do Kai
assert r[0x3A:0x42] == b"ICON01\0\0"
assert r[0x76:0x7E] == b"ICON01\0\0"
assert r[0x74] == 4  # lugar
assert r[0x7E] == 5  # alvo
assert r[0x80:0x86] == b"\x01\x00\x01\x00\x00\x00"  # 1,1,0
assert r[0x90:0x92] == (1).to_bytes(2, "little")  # len(efeitos)
assert r[0x98:0x9A] == (1).to_bytes(2, "little")
assert r[0x9A:] == b"\x00" * 0x1E

# Lista vazia de efeitos
r = magia([], icone="", lugar=0, alvo=5)
assert len(r) == 0x9A
assert r[0x90:0x92] == (0).to_bytes(2, "little")  # len(efeitos) == 0

# Texto vazio de icone (pula o if)
r = magia([b"\x01" * 0x1E], icone="", lugar=0, alvo=7)
assert r[0x18:0x1C] == (0).to_bytes(4, "little")  # nao setou 0x2004000, fica 0
assert r[0x3A:0x42] == b"\x00" * 8  # nao copiou icone
assert r[0x76:0x7E] == b"\x00" * 8
assert r[0x74] == 0  # lugar nao mudou
assert r[0x7E] == 7  # alvo 7 (sem mira)

# Limite alvo: 5 (quem lanca, na hora)
r = magia([], icone="", lugar=0, alvo=5)
assert r[0x7E] == 5

# Limite alvo: 6 (um a mais que 5)
r = magia([], icone="", lugar=0, alvo=6)
assert r[0x7E] == 6

# Limite alvo: 7 (quem lanca, sem mira)
r = magia([], icone="", lugar=0, alvo=7)
assert r[0x7E] == 7

# Limite alvo: 8 (um a mais que 7)
r = magia([], icone="", lugar=0, alvo=8)
assert r[0x7E] == 8

# Limite lugar: 0 (padrao)
r = magia([], icone="ICO", lugar=0, alvo=5)
assert r[0x74] == 0

# Limite lugar: 4 (poderes -> botao)
r = magia([], icone="ICO", lugar=4, alvo=5)
assert r[0x74] == 4

# Limite lugar: 5 (um a mais que 4)
r = magia([], icone="ICO", lugar=5, alvo=5)
assert r[0x74] == 5

# Multiplos efeitos concatenados
r = magia([b"A" * 0x1E, b"B" * 0x1E], icone="", lugar=0, alvo=5)
assert len(r) == 0x9A + 0x3C
assert r[0x90:0x92] == (2).to_bytes(2, "little")
assert r[0x9A:0x9A+0x1E] == b"A" * 0x1E
assert r[0x9A+0x1E:0x9A+0x3C] == b"B" * 0x1E

# icone com 8 chars exatos (sem padding)
r = magia([], icone="ABCDEFGH", lugar=0, alvo=5)
assert r[0x3A:0x42] == b"ABCDEFGH"
assert r[0x76:0x7E] == b"ABCDEFGH"

# icone com mais de 8 chars (trunca em 8)
r = magia([], icone="ABCDEFGHIJ", lugar=0, alvo=5)
assert r[0x3A:0x42] == b"ABCDEFGH"
assert r[0x76:0x7E] == b"ABCDEFGH"

# alvo limite inferior: 0
r = magia([], icone="", lugar=0, alvo=0)
assert r[0x7E] == 0

# alvo limite inferior: 255 (max byte)
r = magia([], icone="", lugar=0, alvo=255)
assert r[0x7E] == 255

# lugar limite: 255
r = magia([], icone="ICO", lugar=255, alvo=5)
assert r[0x74] == 255

# Verifica offset 0x98 (sempre 1)
r = magia([], icone="", lugar=0, alvo=5)
assert r[0x98:0x9A] == (1).to_bytes(2, "little")

# Verifica offset 0x34 (sempre 1)
r = magia([], icone="", lugar=0, alvo=5)
assert r[0x34:0x38] == (1).to_bytes(4, "little")

print("CERTO")
