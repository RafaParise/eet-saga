from funcao import pinta_o_item

# Cabeçalho inválido
assert pinta_o_item(b"WRONG   " + b"\x00" * 110) == set()

# Tamanho insuficiente (< 0x72)
assert pinta_o_item(b"ITM V1  " + b"\x00" * 100) == set()

# Válido mas quantos = 0 (lista vazia de ops)
buf = bytearray(b"ITM V1  " + b"\x00" * 110)
buf[0x6A:0x6E] = (0x72).to_bytes(4, "little")  # onde = 114
buf[0x6E:0x72] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")  # de=0, quantos=0
assert pinta_o_item(bytes(buf)) == set()

# Um op dentro de PINTA (7 = "cor")
buf = bytearray(b"ITM V1  " + b"\x00" * 160)
buf[0x6A:0x6E] = (0x72).to_bytes(4, "little")  # onde = 114
buf[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")  # de=0, quantos=1
buf[0x72:0x74] = (7).to_bytes(2, "little")  # op 7 em onde + 48*0
assert pinta_o_item(bytes(buf)) == {"cor"}

# Três ops seguidos em PINTA (7, 8, 9) - buffer 228 bytes
buf = bytearray(b"ITM V1  " + b"\x00" * 220)
buf[0x6A:0x6E] = (0x72).to_bytes(4, "little")
buf[0x6E:0x72] = (0).to_bytes(2, "little") + (3).to_bytes(2, "little")
buf[0x72:0x74] = (7).to_bytes(2, "little")
buf[0xA2:0xA4] = (8).to_bytes(2, "little")  # onde + 48*1 = 114+48=162
buf[0xD2:0xD4] = (9).to_bytes(2, "little")  # onde + 48*2 = 114+96=210
assert pinta_o_item(bytes(buf)) == {"cor"}

# Op fora de PINTA é ignorado (100 não está no dicionário)
buf = bytearray(b"ITM V1  " + b"\x00" * 160)
buf[0x6A:0x6E] = (0x72).to_bytes(4, "little")
buf[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
buf[0x72:0x74] = (100).to_bytes(2, "little")
assert pinta_o_item(bytes(buf)) == set()

# Limite exato: onde + 48*(k+1) == len(b) → op incluído
# len = 170, onde = 114, onde + 48*(0+1) = 162 <= 170
buf = bytearray(b"ITM V1  " + b"\x00" * 162)
buf[0x6A:0x6E] = (0x72).to_bytes(4, "little")
buf[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
buf[0x72:0x74] = (50).to_bytes(2, "little")  # 50 = "cor"
assert pinta_o_item(bytes(buf)) == {"cor"}

# Um a menos no limite: onde + 48*(k+1) > len(b) → op pulado
# len = 158, onde = 114, onde + 48*(0+1) = 162 > 158
buf = bytearray(b"ITM V1  " + b"\x00" * 150)
buf[0x6A:0x6E] = (0x72).to_bytes(4, "little")
buf[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
buf[0x72:0x74] = (50).to_bytes(2, "little")
assert pinta_o_item(bytes(buf)) == set()

# de > 0 (não começa do zero)
buf = bytearray(b"ITM V1  " + b"\x00" * 220)
buf[0x6A:0x6E] = (0x72).to_bytes(4, "little")
buf[0x6E:0x72] = (1).to_bytes(2, "little") + (2).to_bytes(2, "little")  # de=1, quantos=2
buf[0xA2:0xA4] = (51).to_bytes(2, "little")  # k=1: onde+48*1=162
buf[0xD2:0xD4] = (52).to_bytes(2, "little")  # k=2: onde+48*2=210
assert pinta_o_item(bytes(buf)) == {"cor"}

# Múltiplos ops, alguns em PINTA outros não - buffer 318 bytes
buf = bytearray(b"ITM V1  " + b"\x00" * 310)
buf[0x6A:0x6E] = (0x72).to_bytes(4, "little")
buf[0x6E:0x72] = (0).to_bytes(2, "little") + (4).to_bytes(2, "little")
buf[0x72:0x74] = (7).to_bytes(2, "little")    # k=0: 7 -> "cor"
buf[0xA2:0xA4] = (99).to_bytes(2, "little")   # k=1: 99 -> ignorado
buf[0xD2:0xD4] = (53).to_bytes(2, "little")   # k=2: 53 -> "corpo"
buf[0x102:0x104] = (66).to_bytes(2, "little") # k=3: 66 -> "transparencia"
assert pinta_o_item(bytes(buf)) == {"cor", "corpo", "transparencia"}

print("CERTO")
