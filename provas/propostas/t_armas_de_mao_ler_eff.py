from funcao import ler_eff

def make_eff(op=1, alvo=2, p1=10, p2=20, dur=30, a=40, b=50, res=b"resref\0\0", nd=60, ld=70, salva=80, bs=90, esp=100):
    d = bytearray(0x4C)
    d[0:4] = b"EFF "
    d[0x10:0x14] = op.to_bytes(4, "little")
    d[0x14:0x18] = alvo.to_bytes(4, "little")
    d[0x18:0x1C] = (0).to_bytes(4, "little")
    d[0x1C:0x20] = p1.to_bytes(4, "little", signed=True)
    d[0x20:0x24] = p2.to_bytes(4, "little")
    d[0x28:0x2C] = dur.to_bytes(4, "little")
    d[0x2C:0x2E] = a.to_bytes(2, "little")
    d[0x2E:0x30] = b.to_bytes(2, "little")
    d[0x30:0x38] = res
    d[0x38:0x3C] = nd.to_bytes(4, "little")
    d[0x3C:0x40] = ld.to_bytes(4, "little")
    d[0x40:0x44] = salva.to_bytes(4, "little")
    d[0x44:0x48] = bs.to_bytes(4, "little", signed=True)
    d[0x48:0x4C] = esp.to_bytes(4, "little")
    return bytes(d)

# Caso comum: arquivo .eff v2 válido
r = ler_eff(make_eff())
assert r["op"] == 1
assert r["alvo"] == 2
assert r["p1"] == 10
assert r["p2"] == 20
assert r["dur"] == 30
assert r["chance"] == 0.0  # a=40, b=50 -> 40-50+1=-9 -> max(0, -9) = 0
assert r["res"] == "resref"
assert r["n"] == 60
assert r["lados"] == 70
assert r["salva"] == 80
assert r["bs"] == 90
assert r["esp"] == 100

# Limite chance = 0 (a - b + 1 <= 0 -> a <= b-1)
r2 = ler_eff(make_eff(a=5, b=6))
assert r2["chance"] == 0.0

# Limite chance = 1.0 (a - b + 1 >= 100 -> a >= b+99)
r3 = ler_eff(make_eff(a=105, b=6))
assert r3["chance"] == 1.0

# Chance normal (a - b + 1 = 50)
r4 = ler_eff(make_eff(a=55, b=6))
assert r4["chance"] == 0.5

# Tamanho insuficiente (< 0x4C)
assert ler_eff(b"EFF ") is None

# Magic errado
assert ler_eff(b"XXXX" + b"\0" * 0x48) is None

# Tamanho exato 0x4C com magic certo (zeros) -> chance = 0.01 (a=0,b=0 -> 0-0+1=1)
r5 = ler_eff(make_eff(op=0, alvo=0, p1=0, p2=0, dur=0, a=0, b=0, res=b"\0"*8, nd=0, ld=0, salva=0, bs=0, esp=0))
assert r5["op"] == 0
assert r5["chance"] == 0.01

# p1 negativo (signed int)
r6 = ler_eff(make_eff(p1=-5))
assert r6["p1"] == -5

# bs negativo (signed int)
r7 = ler_eff(make_eff(bs=-10))
assert r7["bs"] == -10

# res com nulls no meio
r8 = ler_eff(make_eff(res=b"ab\0cd\0\0\0"))
assert r8["res"] == "ab"

print("CERTO")
