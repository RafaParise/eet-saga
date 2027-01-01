from funcao import cabeca

# Caso comum: um degrau com efeitos
efeito = b"\x00" * 48
r = cabeca([(1, efeito)])
assert r[:8] == b"SPL V1  "
assert len(r) == 0x72 + 40 + 48

# Dois degraus
r = cabeca([(1, efeito), (5, efeito)])
assert len(r) == 0x72 + 2 * 40 + 2 * 48

# Lista vazia
r = cabeca([])
assert r[:8] == b"SPL V1  "
assert len(r) == 0x72

# alvo=5 (default) com efeito 206 alvo 1 -> vira alvo 2 no fim
efeito_206_alvo1 = b"\xce\0\1" + b"\x00" * 45
r = cabeca([(1, efeito_206_alvo1)], alvo=5)
corpo_final = r[0x72 + 40:]
assert corpo_final[:3] == b"\xce\0\2"

# alvo != 5: nao modifica o efeito
r = cabeca([(1, efeito_206_alvo1)], alvo=1)
corpo_final = r[0x72 + 40:]
assert corpo_final[:3] == b"\xce\0\1"

# alvo=5 com efeito 206 alvo 2: nao modifica
efeito_206_alvo2 = b"\xce\0\2" + b"\x00" * 45
r = cabeca([(1, efeito_206_alvo2)], alvo=5)
corpo_final = r[0x72 + 40:]
assert corpo_final[:3] == b"\xce\0\2"

# Ordenacao: efeito 206 vai para o fim
efeito_normal = b"\x01\0\0" + b"\x00" * 45
efeito_206 = b"\xce\0\1" + b"\x00" * 45
r = cabeca([(1, efeito_normal + efeito_206)], alvo=5)
corpo_final = r[0x72 + 40:]
# Primeiro efeito normal, depois 206 (modificado para alvo 2)
assert corpo_final[:3] == b"\x01\0\0"
assert corpo_final[48:51] == b"\xce\0\2"

# Limite: nivel minimo 0 e 255 (HH)
r = cabeca([(0, efeito)])
assert r[0x72 + 16:0x72 + 18] == (0).to_bytes(2, "little")
r = cabeca([(255, efeito)])
assert r[0x72 + 16:0x72 + 18] == (255).to_bytes(2, "little")

# Limite: alcance 0, 1, 65535 (HH)
r = cabeca([(1, efeito)], alcance=0)
assert r[0x72 + 14:0x72 + 16] == (0).to_bytes(2, "little")
r = cabeca([(1, efeito)], alcance=65535)
assert r[0x72 + 14:0x72 + 16] == (65535).to_bytes(2, "little")

# Limite: vel 0 e 65535
r = cabeca([(1, efeito)], vel=0)
assert r[0x72 + 18:0x72 + 20] == (0).to_bytes(2, "little")
r = cabeca([(1, efeito)], vel=65535)
assert r[0x72 + 18:0x72 + 20] == (65535).to_bytes(2, "little")

# Limite: proj 0 e 65535
r = cabeca([(1, efeito)], proj=0)
assert r[0x72 + 0x26:0x72 + 0x28] == (0).to_bytes(2, "little")
r = cabeca([(1, efeito)], proj=65535)
assert r[0x72 + 0x26:0x72 + 0x28] == (65535).to_bytes(2, "little")

# marcas e livro/icone personalizados
r = cabeca([(1, efeito)], marcas=0x12345678, livro=b"LIVRO123", icone=b"ICONE123")
assert r[0x18:0x1C] == (0x12345678).to_bytes(4, "little")
assert r[0x3A:0x42] == b"LIVRO123"
assert r[0x72 + 4:0x72 + 12] == b"ICONE123"

# Varios efeitos no mesmo degrau (n multiplo de 48)
efeitos2 = b"\x00" * 96
r = cabeca([(1, efeitos2)])
assert r[0x72 + 0x1E:0x72 + 0x20] == (2).to_bytes(2, "little")
assert len(r) == 0x72 + 40 + 96

# Cabecalho fixo: offsets e valores
r = cabeca([(1, efeito)])
assert r[8:12] == (0xFFFFFFFF).to_bytes(4, "little")
assert r[12:16] == (0xFFFFFFFF).to_bytes(4, "little")
assert r[0x18:0x1C] == (0x2004000).to_bytes(4, "little")
assert r[0x1C:0x1E] == (4).to_bytes(2, "little")
assert r[0x34:0x38] == (1).to_bytes(4, "little")
assert r[0x50:0x54] == (0xFFFFFFFF).to_bytes(4, "little")
assert r[0x54:0x58] == (0xFFFFFFFF).to_bytes(4, "little")
# struct.pack_into("<IHI", s, 0x64, 0x72, len(degraus), 0x72 + 40 * len(degraus))
# 0x64-0x67: 0x72 (I), 0x68-0x69: len(degraus) (H), 0x6A-0x6D: offset (I)
assert r[0x64:0x68] == (0x72).to_bytes(4, "little")
assert r[0x68:0x6A] == (1).to_bytes(2, "little")
assert r[0x6A:0x6E] == (0x72 + 40).to_bytes(4, "little")

# Header do degrau: campos fixos
r = cabeca([(1, efeito)], alvo=2, alcance=3, vel=4, proj=5)
h = r[0x72:0x72+40]
assert h[0] == 1
assert h[2] == 4
assert h[12] == 2
assert h[14:16] == (3).to_bytes(2, "little")
assert h[16:18] == (1).to_bytes(2, "little")
assert h[18:20] == (4).to_bytes(2, "little")
assert h[0x1E:0x20] == (1).to_bytes(2, "little")
assert h[0x20:0x22] == (0).to_bytes(2, "little")
assert h[0x26:0x28] == (5).to_bytes(2, "little")

# n acumula efeitos entre degraus
r = cabeca([(1, efeito), (2, efeito)])
h1 = r[0x72:0x72+40]
h2 = r[0x72+40:0x72+80]
assert h1[0x20:0x22] == (0).to_bytes(2, "little")
assert h2[0x20:0x22] == (1).to_bytes(2, "little")

print("CERTO")
