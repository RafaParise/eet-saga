from funcao import com_equipe, struct

# Helper para criar molde com x,y no offset 0x20
def molde_com_xy(x, y):
    m = bytearray(b"M" * 0x160)
    m[0x20:0x24] = x.to_bytes(2, "little") + y.to_bytes(2, "little")
    return bytes(m)

# Caso comum: uma pessoa
# gam: offset 0x20 = 0x40, molde comeca em 0x40
molde_base = b"M" * 0x160
gam = b"\0" * 0x20 + (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little") + b"\0" * 0x18 + molde_base
cre = b"CRE1"
nome = b"Joao"
r = com_equipe(gam, [(nome, cre)])
assert len(r) == len(gam) + len(cre) + 0x160
assert r[0x20:0x28] == (len(gam) + len(cre)).to_bytes(4, "little") + (1).to_bytes(4, "little")
assert r[-0x160:-0x160+2] == (1).to_bytes(2, "little")  # i==0 -> 1
assert r[-0x160+2:-0x160+4] == (0).to_bytes(2, "little")  # i=0
assert r[-0x160+0xC0:-0x160+0xE0] == b"Joao" + b"\0" * 28

# Duas pessoas: i==0 e i==1 (testa branch int(i==0))
gam2 = b"\0" * 0x20 + (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little") + b"\0" * 0x18 + b"M" * 0x160 + b"\0" * 0x40
r2 = com_equipe(gam2, [(b"A", b"C1"), (b"B", b"C2")])
assert len(r2) == len(gam2) + len(b"C1") + len(b"C2") + 2 * 0x160
assert r2[0x20:0x28] == (len(gam2) + len(b"C1") + len(b"C2")).to_bytes(4, "little") + (2).to_bytes(4, "little")
# Primeira ficha: i==0 -> 1
assert r2[-2*0x160:-2*0x160+2] == (1).to_bytes(2, "little")
# Segunda ficha: i==1 -> 0
assert r2[-0x160:-0x160+2] == (0).to_bytes(2, "little")

# Lista vazia: deve atualizar header com len(gente)=0 e devolver gam original + header atualizado
gam3 = b"\0" * 0x20 + (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little") + b"\0" * 0x18 + b"M" * 0x160
r3 = com_equipe(gam3, [])
assert r3 == gam3[:0x20] + len(gam3).to_bytes(4, "little") + (0).to_bytes(4, "little") + gam3[0x28:]

# Nome exatamente 32 bytes (limite do ljust/truncate)
nome32 = b"X" * 32
gam4 = b"\0" * 0x20 + (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little") + b"\0" * 0x18 + b"M" * 0x160 + b"\0" * 0x40
r4 = com_equipe(gam4, [(nome32, b"C")])
assert r4[-0x160+0xC0:-0x160+0xE0] == nome32

# Nome 33 bytes: deve truncar para 32
nome33 = b"Y" * 33
gam5 = b"\0" * 0x20 + (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little") + b"\0" * 0x18 + b"M" * 0x160 + b"\0" * 0x40
r5 = com_equipe(gam5, [(nome33, b"C")])
assert r5[-0x160+0xC0:-0x160+0xE0] == b"Y" * 32

# Nome vazio: deve preencher com 32 nulls
gam6 = b"\0" * 0x20 + (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little") + b"\0" * 0x18 + b"M" * 0x160 + b"\0" * 0x40
r6 = com_equipe(gam6, [(b"", b"C")])
assert r6[-0x160+0xC0:-0x160+0xE0] == b"\0" * 32

# CRE vazio
gam7 = b"\0" * 0x20 + (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little") + b"\0" * 0x18 + b"M" * 0x160 + b"\0" * 0x40
r7 = com_equipe(gam7, [(b"Nome", b"")])
assert len(r7) == len(gam7) + 0x160

# Tres pessoas: testa grade i%3 e i//3 (indices 0,1,2)
molde = molde_com_xy(100, 200)
gam8 = b"\0" * 0x20 + (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little") + b"\0" * 0x18 + molde + b"\0" * 0x40
r8 = com_equipe(gam8, [(b"A", b"C1"), (b"B", b"C2"), (b"C", b"C3")])
# i=0: x+0, y+0 -> 100,200
assert struct.unpack_from("<HH", r8, len(gam8) + len(b"C1") + len(b"C2") + len(b"C3") + 0x20) == (100, 200)
# i=1: x+24, y+0 -> 124,200
assert struct.unpack_from("<HH", r8, len(gam8) + len(b"C1") + len(b"C2") + len(b"C3") + 0x160 + 0x20) == (124, 200)
# i=2: x+48, y+0 -> 148,200
assert struct.unpack_from("<HH", r8, len(gam8) + len(b"C1") + len(b"C2") + len(b"C3") + 2*0x160 + 0x20) == (148, 200)

# Quatro pessoas: i=3 testa i//3 = 1 (y + 20)
gam9 = b"\0" * 0x20 + (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little") + b"\0" * 0x18 + molde + b"\0" * 0x40
r9 = com_equipe(gam9, [(b"A", b"C1"), (b"B", b"C2"), (b"C", b"C3"), (b"D", b"C4")])
# i=3: x+24*(3%3)=x+0, y+20*(3//3)=y+20 -> 100,220
cre_len = len(b"C1") + len(b"C2") + len(b"C3") + len(b"C4")
base9 = len(gam9) + cre_len + 3*0x160  # gam + CREs + 3 fichas antes
assert struct.unpack_from("<HH", r9, base9 + 0x20) == (100, 220)

# Teste de erro: gam muito curto para ler offset 0x20
try:
    com_equipe(b"curto", [(b"N", b"C")])
    assert False, "deveria ter levantado erro"
except (struct.error, ValueError, IndexError):
    pass

# Teste de erro: offset o aponta fora do gam
gam_bad = b"\0" * 0x20 + (0xFFFFFFFF).to_bytes(4, "little") + (0).to_bytes(4, "little")
try:
    com_equipe(gam_bad, [(b"N", b"C")])
    assert False, "deveria ter levantado erro"
except (struct.error, ValueError, IndexError):
    pass

print("CERTO")
