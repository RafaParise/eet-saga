from funcao import grava_bam


class _Frame:
    def __init__(self, h, w, data=b""):
        self.shape = (h, w)
        self._data = data or bytes(h * w)

    def tobytes(self):
        return self._data


pal = bytes(1024)

# Caso comum: 2 quadros, 2 ciclos
q1 = _Frame(10, 20, b"a" * 200)
q2 = _Frame(5, 8, b"b" * 40)
quadros = [(q1, 1, 2), (q2, -3, 4)]
ciclos = [[0], [1]]
r = grava_bam(quadros, ciclos, pal)
assert r[:8] == b"BAM V1  "
# Header: nf=2 (H), nc=2 (B), zero=0 (B), 24 (I), op (I), ol (I)
hdr_nf = int.from_bytes(r[8:10], "little")
hdr_nc = int.from_bytes(r[10:11], "little")
hdr_zero = int.from_bytes(r[11:12], "little")
hdr_24 = int.from_bytes(r[12:16], "little")
hdr_op = int.from_bytes(r[16:20], "little")
hdr_ol = int.from_bytes(r[20:24], "little")
assert hdr_nf == 2
assert hdr_nc == 2
assert hdr_zero == 0
assert hdr_24 == 24
assert hdr_op == 24 + 12 * 2 + 4 * 2
assert hdr_ol == hdr_op + 1024
# ent: 2 frames * 12 bytes = 24 bytes
# cic: 2 cycles * 4 bytes = 8 bytes
# pal: 1024 bytes
# lista: 2 * 2 = 4 bytes
# dados: 200 + 40 = 240 bytes
assert len(r) == 24 + 24 + 8 + 1024 + 4 + 240

# Lista vazia de quadros
r = grava_bam([], [], pal)
assert r[:8] == b"BAM V1  "
hdr_nf = int.from_bytes(r[8:10], "little")
hdr_nc = int.from_bytes(r[10:11], "little")
hdr_op = int.from_bytes(r[16:20], "little")
hdr_ol = int.from_bytes(r[20:24], "little")
assert hdr_nf == 0
assert hdr_nc == 0
assert hdr_op == 24
assert hdr_ol == 24 + 1024
assert len(r) == 24 + 0 + 0 + 1024 + 0 + 0

# Ciclos vazios mas quadros existem (cada ciclo vazio)
quadros = [(_Frame(1, 1, b"x"), 0, 0)]
ciclos = [[]]
r = grava_bam(quadros, ciclos, pal)
hdr_nf = int.from_bytes(r[8:10], "little")
hdr_nc = int.from_bytes(r[10:11], "little")
hdr_op = int.from_bytes(r[16:20], "little")
assert hdr_nf == 1
assert hdr_nc == 1
assert hdr_op == 24 + 12 * 1 + 4 * 1
# lista vazia porque ciclos vazio
assert len(r) == 24 + 12 * 1 + 4 * 1 + 1024 + 2 * 0 + 1

# Paleta vazia: a funcao sempre usa ol = op + 1024, mas concatena pal como vem
quadros = [(_Frame(2, 2, b"x" * 4), 0, 0)]
ciclos = [[0]]
r = grava_bam(quadros, ciclos, b"")
hdr_op = int.from_bytes(r[16:20], "little")
hdr_ol = int.from_bytes(r[20:24], "little")
assert hdr_ol == hdr_op + 1024  # ol sempre op + 1024
# mas o arquivo tem paleta vazia (0 bytes)
assert len(r) == 24 + 12 * 1 + 4 * 1 + 0 + 2 * 1 + 4

# Limites de H (unsigned short max 65535) para width
# _Frame(h, w) -> shape = (h, w) -> function packs w, h
q = _Frame(1, 65535, b"x" * 65535)  # height=1, width=65535
r = grava_bam([(q, 0, 0)], [[0]], pal)
hdr_nf = int.from_bytes(r[8:10], "little")
assert hdr_nf == 1
# frame entry: w=65535, h=1, cx=0, cy=0, offset
ent = r[24:36]
w = int.from_bytes(ent[0:2], "little")
h = int.from_bytes(ent[2:4], "little")
cx = int.from_bytes(ent[4:6], "little", signed=True)
cy = int.from_bytes(ent[6:8], "little", signed=True)
off = int.from_bytes(ent[8:12], "little")
assert w == 65535
assert h == 1
assert cx == 0
assert cy == 0
assert off & 0x80000000 != 0
assert len(r) == 24 + 12 * 1 + 4 * 1 + 1024 + 2 * 1 + 65535

# Limite de h (signed short max 32767) para cx
q = _Frame(1, 1, b"x")
r = grava_bam([(q, 32767, 0)], [[0]], pal)
ent = r[24:36]
cx = int.from_bytes(ent[4:6], "little", signed=True)
assert cx == 32767
assert len(r) == 24 + 12 * 1 + 4 * 1 + 1024 + 2 * 1 + 1

# Limite de h (signed short min -32768) para cy
q = _Frame(1, 1, b"x")
r = grava_bam([(q, 0, -32768)], [[0]], pal)
ent = r[24:36]
cy = int.from_bytes(ent[6:8], "little", signed=True)
assert cy == -32768
assert len(r) == 24 + 12 * 1 + 4 * 1 + 1024 + 2 * 1 + 1

# Offset com bit 0x80000000 setado (frame não comprimido)
q = _Frame(1, 1, b"x")
r = grava_bam([(q, 0, 0)], [[0]], pal)
offset = int.from_bytes(r[24 + 8:24 + 12], "little")
assert offset & 0x80000000 != 0

# Ciclo com múltiplos quadros
quadros = [(_Frame(1, 1, b"1"), 0, 0), (_Frame(1, 1, b"2"), 0, 0), (_Frame(1, 1, b"3"), 0, 0)]
ciclos = [[0, 1, 2]]
r = grava_bam(quadros, ciclos, pal)
hdr_nf = int.from_bytes(r[8:10], "little")
hdr_nc = int.from_bytes(r[10:11], "little")
assert hdr_nf == 3
assert hdr_nc == 1
# cic: len=3, p=0
cic_start = 24 + 12 * 3
cic_data = r[cic_start:cic_start + 4]
clen = int.from_bytes(cic_data[0:2], "little")
cp = int.from_bytes(cic_data[2:4], "little")
assert clen == 3
assert cp == 0
# lista: 3 entries
lista_start = cic_start + 4 + 1024
lista = (
    int.from_bytes(r[lista_start:lista_start + 2], "little"),
    int.from_bytes(r[lista_start + 2:lista_start + 4], "little"),
    int.from_bytes(r[lista_start + 4:lista_start + 6], "little"),
)
assert lista == (0, 1, 2)
assert len(r) == 24 + 12 * 3 + 4 * 1 + 1024 + 2 * 3 + 3

# Vários ciclos, vários quadros
quadros = [(_Frame(2, 2, b"x" * 4), i, i) for i in range(4)]
ciclos = [[0, 1], [2, 3]]
r = grava_bam(quadros, ciclos, pal)
hdr_nf = int.from_bytes(r[8:10], "little")
hdr_nc = int.from_bytes(r[10:11], "little")
assert hdr_nf == 4
assert hdr_nc == 2
# cic: two entries
cic_start = 24 + 12 * 4
cic1_len = int.from_bytes(r[cic_start:cic_start + 2], "little")
cic1_p = int.from_bytes(r[cic_start + 2:cic_start + 4], "little")
cic2_len = int.from_bytes(r[cic_start + 4:cic_start + 6], "little")
cic2_p = int.from_bytes(r[cic_start + 6:cic_start + 8], "little")
assert cic1_len == 2 and cic1_p == 0
assert cic2_len == 2 and cic2_p == 2
# lista: 4 entries
lista_start = cic_start + 8 + 1024
lista = tuple(int.from_bytes(r[lista_start + i * 2:lista_start + (i + 1) * 2], "little") for i in range(4))
assert lista == (0, 1, 2, 3)
assert len(r) == 24 + 12 * 4 + 4 * 2 + 1024 + 2 * 4 + 16

# Um quadro, um ciclo
quadros = [(_Frame(3, 5, b"y" * 15), -1, 2)]
ciclos = [[0]]
r = grava_bam(quadros, ciclos, pal)
hdr_nf = int.from_bytes(r[8:10], "little")
hdr_nc = int.from_bytes(r[10:11], "little")
assert hdr_nf == 1
assert hdr_nc == 1
ent = r[24:36]
w = int.from_bytes(ent[0:2], "little")
h = int.from_bytes(ent[2:4], "little")
cx = int.from_bytes(ent[4:6], "little", signed=True)
cy = int.from_bytes(ent[6:8], "little", signed=True)
assert w == 5
assert h == 3
assert cx == -1
assert cy == 2
assert len(r) == 24 + 12 * 1 + 4 * 1 + 1024 + 2 * 1 + 15

# Dois quadros mesmo ciclo
quadros = [(_Frame(1, 1, b"a"), 0, 0), (_Frame(1, 1, b"b"), 0, 0)]
ciclos = [[0, 1]]
r = grava_bam(quadros, ciclos, pal)
# lista deve ter 2 entradas
lista_start = 24 + 12 * 2 + 4 * 1 + 1024
lista = (
    int.from_bytes(r[lista_start:lista_start + 2], "little"),
    int.from_bytes(r[lista_start + 2:lista_start + 4], "little"),
)
assert lista == (0, 1)

# Ciclo vazio no meio
quadros = [(_Frame(1, 1, b"a"), 0, 0), (_Frame(1, 1, b"b"), 0, 0), (_Frame(1, 1, b"c"), 0, 0)]
ciclos = [[0], [], [1, 2]]
r = grava_bam(quadros, ciclos, pal)
hdr_nf = int.from_bytes(r[8:10], "little")
hdr_nc = int.from_bytes(r[10:11], "little")
assert hdr_nf == 3
assert hdr_nc == 3
# cic entries
cic_start = 24 + 12 * 3
cic1_len = int.from_bytes(r[cic_start:cic_start + 2], "little")
cic1_p = int.from_bytes(r[cic_start + 2:cic_start + 4], "little")
cic2_len = int.from_bytes(r[cic_start + 4:cic_start + 6], "little")
cic2_p = int.from_bytes(r[cic_start + 6:cic_start + 8], "little")
cic3_len = int.from_bytes(r[cic_start + 8:cic_start + 10], "little")
cic3_p = int.from_bytes(r[cic_start + 10:cic_start + 12], "little")
assert cic1_len == 1 and cic1_p == 0
assert cic2_len == 0 and cic2_p == 1
assert cic3_len == 2 and cic3_p == 1
# lista: 3 entries (0, 1, 2)
lista_start = cic_start + 12 + 1024
lista = tuple(int.from_bytes(r[lista_start + i * 2:lista_start + (i + 1) * 2], "little") for i in range(3))
assert lista == (0, 1, 2)

print("CERTO")
