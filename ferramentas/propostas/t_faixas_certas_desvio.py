from funcao import desvio

# Helper para montar bytes sem struct
def p32(v): return v.to_bytes(4, "little")
def p16(v): return v.to_bytes(2, "little")

# Caso comum: q=2, i=0, valores 326 e 324, strings "spell1" e "iwin991"
b = bytearray(1000)
b[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b[0x200+48*0:0x200+48*0+2] = p16(326)
b[0x200+48*1:0x200+48*1+2] = p16(324)
b[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b)) == "spell1"

# q=1 (limite inferior: q < 2) -> retorna ""
b2 = bytearray(1000)
b2[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b2[0x100+0x1E:0x100+0x1E+4] = p16(1) + p16(0)
b2[0x200+48*0:0x200+48*0+2] = p16(326)
b2[0x200+48*1:0x200+48*1+2] = p16(324)
b2[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b2[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b2)) == ""

# q=2 (limite exato: q >= 2) -> prossegue
b3 = bytearray(1000)
b3[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b3[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b3[0x200+48*0:0x200+48*0+2] = p16(326)
b3[0x200+48*1:0x200+48*1+2] = p16(324)
b3[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b3[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b3)) == "spell1"

# q=3 (limite superior: q > 2) -> prossegue
b4 = bytearray(1000)
b4[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b4[0x100+0x1E:0x100+0x1E+4] = p16(3) + p16(0)
b4[0x200+48*0:0x200+48*0+2] = p16(326)
b4[0x200+48*1:0x200+48*1+2] = p16(324)
b4[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b4[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b4)) == "spell1"

# Primeiro valor 325 (limite inferior: != 326) -> retorna ""
b5 = bytearray(1000)
b5[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b5[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b5[0x200+48*0:0x200+48*0+2] = p16(325)
b5[0x200+48*1:0x200+48*1+2] = p16(324)
b5[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b5[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b5)) == ""

# Primeiro valor 326 (limite exato) -> prossegue
b6 = bytearray(1000)
b6[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b6[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b6[0x200+48*0:0x200+48*0+2] = p16(326)
b6[0x200+48*1:0x200+48*1+2] = p16(324)
b6[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b6[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b6)) == "spell1"

# Primeiro valor 327 (limite superior: != 326) -> retorna ""
b7 = bytearray(1000)
b7[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b7[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b7[0x200+48*0:0x200+48*0+2] = p16(327)
b7[0x200+48*1:0x200+48*1+2] = p16(324)
b7[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b7[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b7)) == ""

# Segundo valor 323 (limite inferior: != 324 e != 318) -> retorna ""
b8 = bytearray(1000)
b8[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b8[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b8[0x200+48*0:0x200+48*0+2] = p16(326)
b8[0x200+48*1:0x200+48*1+2] = p16(323)
b8[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b8[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b8)) == ""

# Segundo valor 324 (limite exato: par valido 326,324) -> prossegue
b9 = bytearray(1000)
b9[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b9[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b9[0x200+48*0:0x200+48*0+2] = p16(326)
b9[0x200+48*1:0x200+48*1+2] = p16(324)
b9[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b9[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b9)) == "spell1"

# Segundo valor 318 (limite exato: par valido 326,318) -> prossegue
b10 = bytearray(1000)
b10[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b10[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b10[0x200+48*0:0x200+48*0+2] = p16(326)
b10[0x200+48*1:0x200+48*1+2] = p16(318)
b10[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b10[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b10)) == "spell1"

# Segundo valor 325 (limite superior: != 324 e != 318) -> retorna ""
b11 = bytearray(1000)
b11[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b11[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b11[0x200+48*0:0x200+48*0+2] = p16(326)
b11[0x200+48*1:0x200+48*1+2] = p16(325)
b11[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b11[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b11)) == ""

# este != "iwin991" -> retorna ""
b12 = bytearray(1000)
b12[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b12[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b12[0x200+48*0:0x200+48*0+2] = p16(326)
b12[0x200+48*1:0x200+48*1+2] = p16(324)
b12[0x200+0x14:0x200+0x1C] = b"spell1\0\0"
b12[0x200+48+0x14:0x200+48+0x1C] = b"outro\0\0\0"
assert desvio(bytes(b12)) == ""

# outro == este -> retorna ""
b13 = bytearray(1000)
b13[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b13[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(0)
b13[0x200+48*0:0x200+48*0+2] = p16(326)
b13[0x200+48*1:0x200+48*1+2] = p16(324)
b13[0x200+0x14:0x200+0x1C] = b"iwin991\0"
b13[0x200+48+0x14:0x200+48+0x1C] = b"iwin991\0"
assert desvio(bytes(b13)) == ""

# i=1 (indice diferente) com valores corretos nas posicoes 1 e 2
b14 = bytearray(1000)
b14[0x64:0x64+12] = p32(0x100) + p16(0) + p32(0x200) + p16(0) + p16(0)
b14[0x100+0x1E:0x100+0x1E+4] = p16(2) + p16(1)
b14[0x200+48*1:0x200+48*1+2] = p16(326)
b14[0x200+48*2:0x200+48*2+2] = p16(324)
b14[0x200+48+0x14:0x200+48+0x1C] = b"spell1\0\0"
b14[0x200+96+0x14:0x200+96+0x1C] = b"iwin991\0"
assert desvio(bytes(b14)) == "spell1"

print("CERTO")
