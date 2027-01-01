from funcao import spl

# Caso comum: tipo=1 (nao 4), formas com 1 entrada, efeitos vazios
r = spl(1, 2, 3, "ICON001", [(1, 4, 5, 6, 7, [])])
assert len(r) == 0x72 + 40 + 0
assert r[0:8] == b"SPL V1  "
assert r[0x18:0x1C] == (0).to_bytes(4, "little")  # marcas
assert r[0x1C:0x1E] == (1).to_bytes(2, "little")  # tipo
assert r[0x27] == 13  # seg padrao
assert r[0x34:0x38] == (3).to_bytes(4, "little")  # nivel
assert r[0x38:0x3A] == (1).to_bytes(2, "little")  # contador formas
assert r[0x64:0x68] == (0x72).to_bytes(4, "little")  # offset header
assert r[0x68:0x6A] == (1).to_bytes(2, "little")  # num formas
assert r[0x6A:0x6E] == (0x72 + 40).to_bytes(4, "little")  # offset efeitos
# tipo 1 usa 2; so o tipo 4 usa 4
assert r[0x74:0x76] == (2).to_bytes(2, "little")

# Limite: tipo==4 usa valor 4 no header da forma
r = spl(4, 0, 0, "ICN", [(0, 0, 0, 0, 0, [])])
assert r[0x74:0x76] == (4).to_bytes(2, "little")

# Limite: tipo=3 (um a menos que 4) usa 2
r = spl(3, 0, 0, "ICN", [(0, 0, 0, 0, 0, [])])
assert r[0x74:0x76] == (2).to_bytes(2, "little")

# Limite: tipo=5 (um a mais que 4) usa 2
r = spl(5, 0, 0, "ICN", [(0, 0, 0, 0, 0, [])])
assert r[0x74:0x76] == (2).to_bytes(2, "little")

# Lista vazia de formas: header so, sem blocos de forma
r = spl(1, 2, 3, "ICO", [])
assert len(r) == 0x72
assert r[0x68:0x6A] == (0).to_bytes(2, "little")
assert r[0x6A:0x6E] == (0x72).to_bytes(4, "little")

# Efeitos nao vazios: concatenados no final
r = spl(1, 0, 0, "ICN", [(1, 2, 3, 4, 5, [b"\x01\x02", b"\x03"])])
assert r[-3:] == b"\x01\x02\x03"

# Icone truncado a 8 bytes (encode + pack 8s)
r = spl(1, 0, 0, "ICONE_LONGO_DEMAIS", [(0, 0, 0, 0, 0, [])])
assert r[0x3A:0x42] == b"ICONE_LO"

# Valores maximos cabem nos campos (H=unsigned short, I=unsigned int)
r = spl(0xFFFF, 0xFF, 0xFFFFFFFF, "ICN", [(0xFFFF, 0xFF, 0xFFFF, 0xFFFF, 0xFFFF, [])])
assert len(r) == 0x72 + 40

# Multiplas formas: n acumula efeitos, offsets corretos
# len(efs) = numero de itens na lista, nao bytes totais
r = spl(1, 2, 3, "ICN", [
    (1, 2, 3, 4, 5, [b"\x01"]),
    (6, 7, 8, 9, 10, [b"\x02\x03"]),
])
assert len(r) == 0x72 + 40 * 2 + 3
assert r[0x68:0x6A] == (2).to_bytes(2, "little")  # num formas
assert r[0x6A:0x6E] == (0x72 + 80).to_bytes(4, "little")  # offset efeitos
# Primeira forma (offset 0x72): len(efs) em 0x90, n em 0x92
assert r[0x90:0x92] == (1).to_bytes(2, "little")  # len(efs) da 1a forma = 1 item
assert r[0x92:0x94] == (0).to_bytes(2, "little")  # n da 1a forma = 0
# Segunda forma (offset 0x9A): len(efs) em 0xB8, n em 0xBA
assert r[0xB8:0xBA] == (1).to_bytes(2, "little")  # len(efs) da 2a forma = 1 item
assert r[0xBA:0xBC] == (1).to_bytes(2, "little")  # n da 2a forma = 1 (acumulado)
assert r[-3:] == b"\x01\x02\x03"

# Campos do header principal: marcas, proibe, anim, escola, seg
# struct <IHIHBBB em 0x18: I=marcas(4), H=tipo(2), I=proibe(4), H=anim(2), B=0, B=escola, B=0
r = spl(2, 5, 7, "ICN", [(1, 2, 3, 4, 5, [])], marcas=0x11223344, anim=0x55, proibe=0x66, seg=0x77)
assert r[0x18:0x1C] == (0x11223344).to_bytes(4, "little")  # marcas
assert r[0x1C:0x1E] == (2).to_bytes(2, "little")  # tipo
assert r[0x1E:0x22] == (0x66).to_bytes(4, "little")  # proibe (I = 4 bytes)
assert r[0x22:0x24] == (0x55).to_bytes(2, "little")  # anim (H = 2 bytes)
assert r[0x25] == 5  # escola (B em 0x25)
assert r[0x27] == 0x77  # seg

# Os dois -1 no header (offset 8 e 0x50) - struct.pack usa signed int
r = spl(1, 0, 0, "ICN", [(0, 0, 0, 0, 0, [])])
assert r[8:12] == (-1).to_bytes(4, "little", signed=True)
assert r[12:16] == (-1).to_bytes(4, "little", signed=True)
assert r[0x50:0x54] == (-1).to_bytes(4, "little", signed=True)
assert r[0x54:0x58] == (-1).to_bytes(4, "little", signed=True)

# Campos da forma: tupla e (minimo, alvo, alcance, velocidade, projetil, efs)
# struct.pack: alvo, 0, alcance, minimo, velocidade, 0,0,0,0,0, len(efs), n, 0,0, projetil
r = spl(1, 0, 0, "ICN", [(0x56, 0x12, 0x34, 0x78, 0x9A, [])])  # min=0x56, alvo=0x12, alc=0x34, vel=0x78, proj=0x9A
assert r[0x72] == 1
assert r[0x73] == 0
assert r[0x74:0x76] == (2).to_bytes(2, "little")  # 2 porque tipo!=4
assert r[0x7E] == 0x12  # alvo
assert r[0x80:0x82] == (0x34).to_bytes(2, "little")  # alcance
assert r[0x82:0x84] == (0x56).to_bytes(2, "little")  # minimo
assert r[0x84:0x86] == (0x78).to_bytes(2, "little")  # velocidade
assert r[0x98:0x9A] == (0x9A).to_bytes(2, "little")  # projetil (ultimo H em 0x98)

# escola no header principal (byte 0x25 = escola)
r = spl(1, 0xAB, 0, "ICN", [(0, 0, 0, 0, 0, [])])
assert r[0x25] == 0xAB

print("CERTO")
