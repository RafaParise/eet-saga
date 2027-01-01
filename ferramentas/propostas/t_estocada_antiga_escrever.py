from funcao import escrever


class Frame:
    def __init__(self, w, h, data):
        self.shape = (h, w)
        self._data = data

    def tobytes(self):
        return self._data


def read_u16(b, o):
    return int.from_bytes(b[o:o+2], "little")


def read_u32(b, o):
    return int.from_bytes(b[o:o+4], "little")


# Caso comum: 2 quadros, 2 ciclos
q1 = Frame(10, 8, b"x" * 80)
q2 = Frame(5, 5, b"y" * 25)
quadros = [(q1, 1, 2), (q2, -1, -2)]
ciclos = [[0, 1], [1]]
paleta = b"p" * 1024
transp = 0
res = escrever(quadros, ciclos, paleta, transp)
assert res[:8] == b"BAM V1  "
expected_len = 24 + 12 * 2 + 4 * 2 + 1024 + 2 * 3 + 80 + 25
assert len(res) == expected_len

# Lista vazia de quadros
quadros_v = []
ciclos_v = [[0]]
paleta_v = b"p" * 1024
res_v = escrever(quadros_v, ciclos_v, paleta_v, 0)
assert res_v[:8] == b"BAM V1  "
assert read_u16(res_v, 8) == 0

# Lista vazia de ciclos
quadros_c = [(Frame(1, 1, b"z"), 0, 0)]
ciclos_c = []
paleta_c = b"p" * 1024
res_c = escrever(quadros_c, ciclos_c, paleta_c, 0)
assert res_c[:8] == b"BAM V1  "
assert read_u16(res_c, 10) == 0

# Limite transp: 0 e 255 passam (cabem em B)
for t in (0, 255):
    r = escrever([(Frame(1, 1, b"a"), 0, 0)], [[0]], b"p" * 1024, t)
    assert r[11] == t

# Um quadro, um ciclo
q = Frame(2, 2, b"abcd")
res1 = escrever([(q, 0, 0)], [[0]], b"p" * 1024, 0)
assert res1[:8] == b"BAM V1  "
assert read_u16(res1, 8) == 1
assert read_u16(res1, 10) == 1

# Ciclo com múltiplos índices: tab tem 4 entradas (0,0,1,1)
ciclos_m = [[0, 0, 1, 1]]
res_m = escrever([(Frame(1, 1, b"a"), 0, 0), (Frame(1, 1, b"b"), 0, 0)], ciclos_m, b"p" * 1024, 0)
ol = read_u32(res_m, 20)
tab = [read_u16(res_m, ol + 2 * i) for i in range(4)]
assert tab == [0, 0, 1, 1]

# Offsets calculados corretamente
q3 = Frame(4, 4, b"d" * 16)
res_off = escrever([(q3, 5, -3)], [[0]], b"p" * 1024, 1)
of = read_u32(res_off, 12)
op = read_u32(res_off, 16)
ol = read_u32(res_off, 20)
assert of == 24
assert op == 24 + 12 * 1 + 4 * 1
assert ol == op + 1024

# Paleta de tamanho diferente (função não valida, apenas concatena)
paleta_curta = b"p" * 500
res_p = escrever([(Frame(1, 1, b"a"), 0, 0)], [[0]], paleta_curta, 0)
assert paleta_curta in res_p

# Quadro com coordenadas negativas (limite h/hh)
q4 = Frame(1, 1, b"z")
res_neg = escrever([(q4, -32768, 32767)], [[0]], b"p" * 1024, 0)
cx = read_u16(res_neg, 24 + 4)
cy = read_u16(res_neg, 24 + 6)
assert cx == 65536 - 32768
assert cy == 32767

# Múltiplos ciclos vazios
ciclos_v2 = [[], [], [0]]
res_v2 = escrever([(Frame(1, 1, b"a"), 0, 0)], ciclos_v2, b"p" * 1024, 0)
assert read_u16(res_v2, 10) == 3

print("CERTO")
