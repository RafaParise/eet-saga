from funcao import so_um, struct as st

# Dados mínimos válidos: 240 bytes
# 0x64: o=0x80 (128), n=2
# Entradas em 0x80 e 0xB8, cada uma 0x38 bytes
# 0x1E: será sobrescrito
# 0x22: valor original para máscara
# k+0x2C: 0xAC e 0xE4 (3 H cada)

def base():
    d = bytearray(240)
    st.pack_into("<IH", d, 0x64, 0x80, 2)  # o=128, n=2
    st.pack_into("<I", d, 0x22, 0x12345678)  # valor para máscara
    return bytes(d)

# Caso comum: golpe=1 (meio dos 3)
d = base()
r = so_um(d, 1)
assert r[0xAC:0xB2] == st.pack("<3H", 0, 100, 0), "golpe 1 no primeiro"
assert r[0xE4:0xEA] == st.pack("<3H", 0, 100, 0), "golpe 1 no segundo"
assert r[0x1E:0x26] == st.pack("<II", 0, 0x5678), "máscara 0xFFFF em 0x22"

# Golpe 0 (primeiro)
d = base()
r = so_um(d, 0)
assert r[0xAC:0xB2] == st.pack("<3H", 100, 0, 0), "golpe 0"
assert r[0xE4:0xEA] == st.pack("<3H", 100, 0, 0), "golpe 0 segundo"

# Golpe 2 (último)
d = base()
r = so_um(d, 2)
assert r[0xAC:0xB2] == st.pack("<3H", 0, 0, 100), "golpe 2"
assert r[0xE4:0xEA] == st.pack("<3H", 0, 0, 100), "golpe 2 segundo"

# Limite: golpe=-1 (fora da faixa, zera todos)
d = base()
r = so_um(d, -1)
assert r[0xAC:0xB2] == st.pack("<3H", 0, 0, 0), "golpe -1 zera"
assert r[0xE4:0xEA] == st.pack("<3H", 0, 0, 0), "golpe -1 zera segundo"

# Limite: golpe=3 (fora da faixa, zera todos)
d = base()
r = so_um(d, 3)
assert r[0xAC:0xB2] == st.pack("<3H", 0, 0, 0), "golpe 3 zera"
assert r[0xE4:0xEA] == st.pack("<3H", 0, 0, 0), "golpe 3 zera segundo"

# n=0 (loop não roda, só máscara)
d = bytearray(240)
st.pack_into("<IH", d, 0x64, 0x80, 0)
st.pack_into("<I", d, 0x22, 0xABCDEF00)
r = so_um(bytes(d), 1)
assert r[0x1E:0x26] == st.pack("<II", 0, 0xEF00), "n=0 só máscara"

# golpe não-int (str) não entra no if, só máscara
d = base()
r = so_um(d, "x")
assert r[0xAC:0xB2] == st.pack("<3H", 0, 0, 0), "golpe str não muda golpes"
assert r[0x1E:0x26] == st.pack("<II", 0, 0x5678), "golpe str só máscara"

# golpe=None não entra no if
d = base()
r = so_um(d, None)
assert r[0xAC:0xB2] == st.pack("<3H", 0, 0, 0), "golpe None não muda golpes"

# Dados curtos (menos que 0x64+6) -> struct.error
try:
    so_um(b"curto", 1)
except st.error:
    pass
else:
    assert False, "dados curtos deviam dar struct.error"

print("CERTO")
