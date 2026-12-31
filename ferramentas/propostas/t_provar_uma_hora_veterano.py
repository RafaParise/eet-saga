from funcao import veterano

# Helper: little-endian bytes
def u16(v): return v.to_bytes(2, "little")
def u32(v): return v.to_bytes(4, "little")

# Caso comum: n=1, valor em +2 == 0 -> escreve vida no offset calculado
gam = bytearray(1000)
gam[0x20:0x28] = u32(100) + u32(1)  # o=100, n=1
gam[102:104] = u16(0)                # valor 0 em o+2
gam[104:108] = u32(200)              # base offset 200 em o+4
resultado = veterano(bytes(gam), vida=123)
assert resultado[200 + 0x24:200 + 0x24 + 2] == u16(123)
assert resultado[200 + 0x24 + 2:200 + 0x24 + 4] == u16(123)

# Lista vazia: n=0 -> loop não executa, retorna igual
gam = bytearray(100)
gam[0x20:0x28] = u32(50) + u32(0)
assert veterano(bytes(gam)) == bytes(gam)

# Valor em +2 != 0 (1) -> não escreve (pega se == virar !=)
gam = bytearray(1000)
gam[0x20:0x28] = u32(100) + u32(1)
gam[102:104] = u16(1)
gam[104:108] = u32(200)
resultado = veterano(bytes(gam), vida=999)
assert resultado[200 + 0x24:200 + 0x24 + 2] != u16(999)

# Valor em +2 = 65535 (limite u16) -> não escreve
gam = bytearray(1000)
gam[0x20:0x28] = u32(100) + u32(1)
gam[102:104] = u16(65535)
gam[104:108] = u32(200)
resultado = veterano(bytes(gam), vida=777)
assert resultado[200 + 0x24:200 + 0x24 + 2] != u16(777)

# Múltiplas entradas: uma com 0 (escreve), outra com 1 (não escreve)
gam = bytearray(2000)
gam[0x20:0x28] = u32(100) + u32(2)
gam[100 + 352 * 0 + 2:100 + 352 * 0 + 4] = u16(0)
gam[100 + 352 * 0 + 4:100 + 352 * 0 + 8] = u32(200)
gam[100 + 352 * 1 + 2:100 + 352 * 1 + 4] = u16(1)
gam[100 + 352 * 1 + 4:100 + 352 * 1 + 8] = u32(300)
resultado = veterano(bytes(gam), vida=42)
assert resultado[200 + 0x24:200 + 0x24 + 2] == u16(42)
assert resultado[300 + 0x24:300 + 0x24 + 2] != u16(42)

# n=2, ambas com 0 -> ambas escrevem
gam = bytearray(2000)
gam[0x20:0x28] = u32(100) + u32(2)
gam[100 + 352 * 0 + 2:100 + 352 * 0 + 4] = u16(0)
gam[100 + 352 * 0 + 4:100 + 352 * 0 + 8] = u32(200)
gam[100 + 352 * 1 + 2:100 + 352 * 1 + 4] = u16(0)
gam[100 + 352 * 1 + 4:100 + 352 * 1 + 8] = u32(300)
resultado = veterano(bytes(gam), vida=55)
assert resultado[200 + 0x24:200 + 0x24 + 2] == u16(55)
assert resultado[300 + 0x24:300 + 0x24 + 2] == u16(55)

# n=3, padrão 0,1,0 -> primeira e terceira escrevem
gam = bytearray(3000)
gam[0x20:0x28] = u32(100) + u32(3)
gam[100 + 352 * 0 + 2:100 + 352 * 0 + 4] = u16(0)
gam[100 + 352 * 0 + 4:100 + 352 * 0 + 8] = u32(200)
gam[100 + 352 * 1 + 2:100 + 352 * 1 + 4] = u16(1)
gam[100 + 352 * 1 + 4:100 + 352 * 1 + 8] = u32(300)
gam[100 + 352 * 2 + 2:100 + 352 * 2 + 4] = u16(0)
gam[100 + 352 * 2 + 4:100 + 352 * 2 + 8] = u32(400)
resultado = veterano(bytes(gam), vida=88)
assert resultado[200 + 0x24:200 + 0x24 + 2] == u16(88)
assert resultado[300 + 0x24:300 + 0x24 + 2] != u16(88)
assert resultado[400 + 0x24:400 + 0x24 + 2] == u16(88)

# vida default (250) quando não passado
gam = bytearray(1000)
gam[0x20:0x28] = u32(100) + u32(1)
gam[102:104] = u16(0)
gam[104:108] = u32(200)
resultado = veterano(bytes(gam))
assert resultado[200 + 0x24:200 + 0x24 + 2] == u16(250)

# vida = 0 (limite inferior) -> escreve 0
gam = bytearray(1000)
gam[0x20:0x28] = u32(100) + u32(1)
gam[102:104] = u16(0)
gam[104:108] = u32(200)
resultado = veterano(bytes(gam), vida=0)
assert resultado[200 + 0x24:200 + 0x24 + 2] == u16(0)

# vida = 65535 (limite superior u16) -> escreve 65535
gam = bytearray(1000)
gam[0x20:0x28] = u32(100) + u32(1)
gam[102:104] = u16(0)
gam[104:108] = u32(200)
resultado = veterano(bytes(gam), vida=65535)
assert resultado[200 + 0x24:200 + 0x24 + 2] == u16(65535)

# o = 0 (offset base no início do arquivo)
gam = bytearray(1000)
gam[0x20:0x28] = u32(0) + u32(1)
gam[0 + 2:0 + 4] = u16(0)
gam[0 + 4:0 + 8] = u32(50)
resultado = veterano(bytes(gam), vida=11)
assert resultado[50 + 0x24:50 + 0x24 + 2] == u16(11)

print("CERTO")
