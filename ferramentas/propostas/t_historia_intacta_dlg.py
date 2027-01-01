from funcao import dlg

# Helper: monta header DLG com 10 uint32 a partir do offset 8
# header = "DLG " + 4 bytes padding + 10 * 4 bytes = 48 bytes total
def hdr(ns, os_, nt, ot, oe, ne, oc, nc, oa, na):
    return b"DLG " + (0).to_bytes(4, "little") + b"".join(v.to_bytes(4, "little") for v in (ns, os_, nt, ot, oe, ne, oc, nc, oa, na))

# 1. Cabeçalho inválido (não começa com "DLG ") -> lista vazia
assert dlg(b"XXXX") == []

# 2. Cabeçalho válido, zero estados (ns=0) -> lista vazia
assert dlg(hdr(0, 48, 0, 48, 48, 0, 48, 0, 48, 0)) == []

# 3. Um estado, zero transições, zero textos
# Buffer: header(48) + estado(16) = 64 bytes
# ns=1, os_=48, nt=0, ot=48, oe=48, ne=0, oc=48, nc=0, oa=48, na=0
# estado em os_=48: tx=0, p=0, n=0, i=0
assert dlg(hdr(1, 48, 0, 48, 48, 0, 48, 0, 48, 0) + (0).to_bytes(16, "little")) == [(0, "", [])]

# 4. Um estado, uma transição fim (f&8=1), sem textos
# Buffer: header(48) + estado(16) + trans(32) = 96 bytes
# ns=1, os_=48, nt=1, ot=64, oe=96, ne=0, oc=96, nc=0, oa=96, na=0
# transição em ot=64: f=8, tx=0, di=0, ic=0, ia=0, prox=b"", para=0 (32 bytes)
# estado em os_=48: tx=0, p=0, n=1, i=0
h = hdr(1, 48, 1, 64, 96, 0, 96, 0, 96, 0)
estado = b"".join(v.to_bytes(4, "little") for v in (0, 0, 1, 0))
trans = b"".join(v.to_bytes(4, "little") for v in (8, 0, 0, 0, 0)) + b"\0" * 8 + (0).to_bytes(4, "little")
assert dlg(h + estado + trans) == [(0, "", [(0xFFFFFFFF, 0xFFFFFFFF, "", "", "", -1)])]

# 5. Transição não-fim (f&8=0), prox decodificado em maiúsculas
# f=0, prox=b"ABC\0\0\0\0\0" -> "ABC"
h = hdr(1, 48, 1, 64, 96, 0, 96, 0, 96, 0)
estado = b"".join(v.to_bytes(4, "little") for v in (0, 0, 1, 0))
trans = b"".join(v.to_bytes(4, "little") for v in (0, 0, 0, 0, 0)) + b"ABC\0\0\0\0\0" + (0).to_bytes(4, "little")
assert dlg(h + estado + trans) == [(0, "", [(0xFFFFFFFF, 0xFFFFFFFF, "", "", "ABC", 0)])]

# 6. Flags de texto/condição/ação/diário (f&1, f&2, f&4, f&16)
# f=1|2|4|16=23, com índices válidos nas tabelas
# Buffer: header(48) + estado(16) + trans(32) + tab_est(8) + tab_con(8) + tab_aco(8) + textos(12) = 132 bytes
# ne=1, nc=1, na=1 -> tabelas em oe=96, oc=104, oa=112
# cada tabela: 1 entrada (offset, size) = 8 bytes
# textos em 120, 124, 128
h = hdr(1, 48, 1, 64, 96, 1, 104, 1, 112, 1)
estado = b"".join(v.to_bytes(4, "little") for v in (0, 0, 1, 0))
trans = b"".join(v.to_bytes(4, "little") for v in (23, 0, 0, 0, 0)) + b"\0" * 8 + (0).to_bytes(4, "little")
# tabelas: (offset, size) para cada
tab_est = (120).to_bytes(4, "little") + (4).to_bytes(4, "little")
tab_con = (124).to_bytes(4, "little") + (4).to_bytes(4, "little")
tab_aco = (128).to_bytes(4, "little") + (4).to_bytes(4, "little")
textos = b"EST\0CON\0ACO\0"
# estado tx=0 (inteiro), pega(est, 0)="EST"
# transição: tx=0 (inteiro, pois f&1), di=0 (inteiro, pois f&16), pega(con,0)="CON", pega(aco,0)="ACO"
assert dlg(h + estado + trans + tab_est + tab_con + tab_aco + textos) == [(0, "EST", [(0, 0, "CON", "ACO", "", 0)])]

# 7. Índice fora do limite em pega -> string vazia
# ic=5 mas nc=1 -> pega(con, 5) == ""
# Buffer: header(48) + estado(16) + trans(32) + tab_con(8) + textos(4) = 108 bytes
h = hdr(1, 48, 1, 64, 96, 0, 96, 1, 96, 0)
estado = b"".join(v.to_bytes(4, "little") for v in (0, 0, 1, 0))
trans = b"".join(v.to_bytes(4, "little") for v in (2, 0, 0, 5, 0)) + b"\0" * 8 + (0).to_bytes(4, "little")
tab_con = (104).to_bytes(4, "little") + (4).to_bytes(4, "little")
textos = b"CON\0"
assert dlg(h + estado + trans + tab_con + textos) == [(0, "", [(0xFFFFFFFF, 0xFFFFFFFF, "", "", "", 0)])]

# 8. Índice exato no limite (i == len) -> string vazia
# ic=1, nc=1 -> pega(con, 1) == ""
h = hdr(1, 48, 1, 64, 96, 0, 96, 1, 96, 0)
estado = b"".join(v.to_bytes(4, "little") for v in (0, 0, 1, 0))
trans = b"".join(v.to_bytes(4, "little") for v in (2, 0, 0, 1, 0)) + b"\0" * 8 + (0).to_bytes(4, "little")
tab_con = (104).to_bytes(4, "little") + (4).to_bytes(4, "little")
textos = b"CON\0"
assert dlg(h + estado + trans + tab_con + textos) == [(0, "", [(0xFFFFFFFF, 0xFFFFFFFF, "", "", "", 0)])]

# 9. Índice um a menos do limite (i == len-1) -> pega o texto
# ic=0, nc=1 -> pega(con, 0) == "CON"
h = hdr(1, 48, 1, 64, 96, 0, 96, 1, 96, 0)
estado = b"".join(v.to_bytes(4, "little") for v in (0, 0, 1, 0))
trans = b"".join(v.to_bytes(4, "little") for v in (2, 0, 0, 0, 0)) + b"\0" * 8 + (0).to_bytes(4, "little")
tab_con = (104).to_bytes(4, "little") + (4).to_bytes(4, "little")
textos = b"CON\0"
assert dlg(h + estado + trans + tab_con + textos) == [(0, "", [(0xFFFFFFFF, 0xFFFFFFFF, "CON", "", "", 0)])]

# 10. Múltiplos estados, cada um com suas transições
# ns=2, os_=48, nt=2, ot=80, oe=144, ne=0, oc=144, nc=0, oa=144, na=0
# Buffer: header(48) + estados(32) + trans0(32) + trans1(32) = 144 bytes
# estado 0: tx=0, p=0, n=1, i=0
# estado 1: tx=0, p=1, n=1, i=1
# trans 0: f=8 (fim), trans 1: f=0 (não-fim, prox="XYZ")
h = hdr(2, 48, 2, 80, 144, 0, 144, 0, 144, 0)
estados = b"".join(v.to_bytes(4, "little") for v in (0, 0, 1, 0, 0, 1, 1, 1))
trans0 = b"".join(v.to_bytes(4, "little") for v in (8, 0, 0, 0, 0)) + b"\0" * 8 + (0).to_bytes(4, "little")
trans1 = b"".join(v.to_bytes(4, "little") for v in (0, 0, 0, 0, 0)) + b"XYZ\0\0\0\0\0" + (0).to_bytes(4, "little")
assert dlg(h + estados + trans0 + trans1) == [
    (0, "", [(0xFFFFFFFF, 0xFFFFFFFF, "", "", "", -1)]),
    (0, "", [(0xFFFFFFFF, 0xFFFFFFFF, "", "", "XYZ", 0)])
]

# 11. Estado com n=0 transições -> lista vazia de transições
# Buffer: header(48) + estado(16) + trans(32) = 96 bytes
h = hdr(1, 48, 1, 64, 96, 0, 96, 0, 96, 0)
estado = b"".join(v.to_bytes(4, "little") for v in (0, 0, 0, 0))
trans = b"".join(v.to_bytes(4, "little") for v in (8, 0, 0, 0, 0)) + b"\0" * 8 + (0).to_bytes(4, "little")
assert dlg(h + estado + trans) == [(0, "", [])]

# 12. Texto de estado vazio (tx=0 mas ne=0) -> ""
# Buffer: header(48) + estado(16) = 64 bytes
h = hdr(1, 48, 0, 48, 48, 0, 48, 0, 48, 0)
estado = b"".join(v.to_bytes(4, "little") for v in (0, 0, 0, 0))
assert dlg(h + estado) == [(0, "", [])]

print("CERTO")
