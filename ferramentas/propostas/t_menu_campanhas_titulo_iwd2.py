from funcao import titulo_iwd2

# Caso comum: BAM valido com 10 quadros, nc=1, quadro 10 com n=1 e ICEWIND correto
header = b"BAM V2  "
nf, nc, nb = 10, 1, 0
of, oc, ob = 32, 0, 152
frame10_bytes = (605).to_bytes(2, "little") + (100).to_bytes(2, "little") + (0).to_bytes(2, "little", signed=True) + (0).to_bytes(2, "little", signed=True) + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
icewind_bytes = (4021).to_bytes(4, "little") + (349).to_bytes(4, "little") + (449).to_bytes(4, "little") + (605).to_bytes(4, "little") + (108).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little")
bam_valido = (
    header
    + nf.to_bytes(4, "little")
    + nc.to_bytes(4, "little")
    + nb.to_bytes(4, "little")
    + of.to_bytes(4, "little")
    + oc.to_bytes(4, "little")
    + ob.to_bytes(4, "little")
    + b"\x00" * 108
    + frame10_bytes
    + icewind_bytes
)
result = titulo_iwd2(bam_valido)
assert result is not None
assert len(result) == 252
assert result[:8] == b"BAM V2  "

# nf2=11, nc2=1, nb2=3, of2=32, oc2=164, ob2=168 (little endian 4 bytes each at offset 8)
assert result[8:12] == (11).to_bytes(4, "little")   # nf+1
assert result[12:16] == (1).to_bytes(4, "little")   # nc
assert result[16:20] == (3).to_bytes(4, "little")   # nb+3
assert result[20:24] == (32).to_bytes(4, "little")  # of
assert result[24:28] == (164).to_bytes(4, "little") # oc = ini + len(quadros)
assert result[28:32] == (168).to_bytes(4, "little") # ob = oc + 4

# Quadro 10 (indice 10) em of+12*10 = 32+120 = 152, 12 bytes HHhhHH
# nb do quadro 10 (ultimos 2 bytes) deve ser 3
assert result[152+10:152+12] == (3).to_bytes(2, "little")

# HH apos quadros: em 8+24+132 = 164, valor (11, 0)
assert result[164:166] == (11).to_bytes(2, "little")
assert result[166:168] == (0).to_bytes(2, "little")

# Blocos comecam em 168, 3 blocos de 28 bytes = 84 bytes
blocos = result[168:252]
assert len(blocos) == 84

# Bloco 0: (4021, 454, 449, 392, 100, 50, 0)
assert blocos[0:4] == (4021).to_bytes(4, "little")
assert blocos[4:8] == (454).to_bytes(4, "little")   # px + 105 = 349 + 105
assert blocos[8:12] == (449).to_bytes(4, "little")
assert blocos[12:16] == (392).to_bytes(4, "little")
assert blocos[16:20] == (100).to_bytes(4, "little")
assert blocos[20:24] == (50).to_bytes(4, "little")
assert blocos[24:28] == (0).to_bytes(4, "little")

# Bloco 1: (4021, 456, 449, 48, 100, 456, 0)
assert blocos[28:32] == (4021).to_bytes(4, "little")
assert blocos[32:36] == (456).to_bytes(4, "little")  # px + 107 = 349 + 107
assert blocos[36:40] == (449).to_bytes(4, "little")
assert blocos[40:44] == (48).to_bytes(4, "little")
assert blocos[44:48] == (100).to_bytes(4, "little")
assert blocos[48:52] == (456).to_bytes(4, "little")
assert blocos[52:56] == (0).to_bytes(4, "little")

# Bloco 2: (4021, 456, 449, 48, 100, 504, 0)
assert blocos[56:60] == (4021).to_bytes(4, "little")
assert blocos[60:64] == (456).to_bytes(4, "little")
assert blocos[64:68] == (449).to_bytes(4, "little")
assert blocos[68:72] == (48).to_bytes(4, "little")
assert blocos[72:76] == (100).to_bytes(4, "little")
assert blocos[76:80] == (504).to_bytes(4, "little")
assert blocos[80:84] == (0).to_bytes(4, "little")

# Header errado
assert titulo_iwd2(b"BAM V1  " + b"\x00" * 100) is None

# Bytes vazios
assert titulo_iwd2(b"") is None

# nf = 9 (limite inferior)
bam_nf9 = header + (9).to_bytes(4, "little") + nc.to_bytes(4, "little") + nb.to_bytes(4, "little") + of.to_bytes(4, "little") + oc.to_bytes(4, "little") + ob.to_bytes(4, "little") + b"\x00" * 200
assert titulo_iwd2(bam_nf9) is None

# nf = 11 (limite superior)
bam_nf11 = header + (11).to_bytes(4, "little") + nc.to_bytes(4, "little") + nb.to_bytes(4, "little") + of.to_bytes(4, "little") + oc.to_bytes(4, "little") + ob.to_bytes(4, "little") + b"\x00" * 200
assert titulo_iwd2(bam_nf11) is None

# nc = 0 (limite inferior)
bam_nc0 = header + nf.to_bytes(4, "little") + (0).to_bytes(4, "little") + nb.to_bytes(4, "little") + of.to_bytes(4, "little") + oc.to_bytes(4, "little") + ob.to_bytes(4, "little") + b"\x00" * 200
assert titulo_iwd2(bam_nc0) is None

# nc = 2 (limite superior)
bam_nc2 = header + nf.to_bytes(4, "little") + (2).to_bytes(4, "little") + nb.to_bytes(4, "little") + of.to_bytes(4, "little") + oc.to_bytes(4, "little") + ob.to_bytes(4, "little") + b"\x00" * 200
assert titulo_iwd2(bam_nc2) is None

# Quadro 10 com n = 0 (limite inferior)
frame10_n0_bytes = (605).to_bytes(2, "little") + (100).to_bytes(2, "little") + (0).to_bytes(2, "little", signed=True) + (0).to_bytes(2, "little", signed=True) + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
bam_n0 = (
    header
    + nf.to_bytes(4, "little")
    + nc.to_bytes(4, "little")
    + nb.to_bytes(4, "little")
    + of.to_bytes(4, "little")
    + oc.to_bytes(4, "little")
    + ob.to_bytes(4, "little")
    + b"\x00" * 108
    + frame10_n0_bytes
    + icewind_bytes
)
assert titulo_iwd2(bam_n0) is None

# Quadro 10 com n = 2 (limite superior)
frame10_n2_bytes = (605).to_bytes(2, "little") + (100).to_bytes(2, "little") + (0).to_bytes(2, "little", signed=True) + (0).to_bytes(2, "little", signed=True) + (0).to_bytes(2, "little") + (2).to_bytes(2, "little")
bam_n2 = (
    header
    + nf.to_bytes(4, "little")
    + nc.to_bytes(4, "little")
    + nb.to_bytes(4, "little")
    + of.to_bytes(4, "little")
    + oc.to_bytes(4, "little")
    + ob.to_bytes(4, "little")
    + b"\x00" * 108
    + frame10_n2_bytes
    + icewind_bytes
)
assert titulo_iwd2(bam_n2) is None

# ICEWIND errado (um valor diferente)
icewind_errado_bytes = (4021).to_bytes(4, "little") + (349).to_bytes(4, "little") + (449).to_bytes(4, "little") + (605).to_bytes(4, "little") + (108).to_bytes(4, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little")
bam_icewind_errado = (
    header
    + nf.to_bytes(4, "little")
    + nc.to_bytes(4, "little")
    + nb.to_bytes(4, "little")
    + of.to_bytes(4, "little")
    + oc.to_bytes(4, "little")
    + ob.to_bytes(4, "little")
    + b"\x00" * 108
    + frame10_bytes
    + icewind_errado_bytes
)
assert titulo_iwd2(bam_icewind_errado) is None

print("CERTO")
