from funcao import valor_do_kit

class MockL:
    def __init__(self, data):
        self._data = data
    def ler(self, *args):
        return self._data.encode("latin1")

# Caso comum: kit encontrado, 0x4000 < k < 0x8000 -> k = 0x4000 | int(w[0])
# w[0]="100" (0x64), w[1]="KIT_A", w[9]="0x5000" (20480, entre 0x4000 e 0x8000)
# k = 0x4000 | 0x64 = 0x4064 -> retorno: (0x4064 & 0xFFFF) << 16 | 0x4064 >> 16 = 0x40640000 | 0 = 0x40640000
l1 = MockL("x\nx\nx\n100 KIT_A x x x x x x x 0x5000\n")
assert valor_do_kit(l1, "KIT_A") == 0x40640000

# Limite inferior: k = 0x4001 (um acima de 0x4000) -> entra no if
# w[0]="200" (0xC8), w[9]="0x4001" -> k = 0x4000 | 0xC8 = 0x40C8 -> retorno 0x40C80000
l2 = MockL("x\nx\nx\n200 KIT_B x x x x x x x 0x4001\n")
assert valor_do_kit(l2, "KIT_B") == 0x40C80000

# Limite superior: k = 0x7FFF (um abaixo de 0x8000) -> entra no if
# w[0]="300" (0x12C), w[9]="0x7FFF" -> k = 0x4000 | 0x12C = 0x412C -> retorno 0x412C0000
l3 = MockL("x\nx\nx\n300 KIT_C x x x x x x x 0x7FFF\n")
assert valor_do_kit(l3, "KIT_C") == 0x412C0000

# k = 0x4000 exato -> NÃO entra no if (0x4000 < k é falso) -> k = 0x4000
# retorno: (0x4000 & 0xFFFF) << 16 | 0x4000 >> 16 = 0x40000000 | 0 = 0x40000000
l4 = MockL("x\nx\nx\n400 KIT_D x x x x x x x 0x4000\n")
assert valor_do_kit(l4, "KIT_D") == 0x40000000

# k = 0x8000 exato -> NÃO entra no if (k < 0x8000 é falso) -> k = 0x8000
# retorno: (0x8000 & 0xFFFF) << 16 | 0x8000 >> 16 = 0x80000000 | 0 = 0x80000000
l5 = MockL("x\nx\nx\n500 KIT_E x x x x x x x 0x8000\n")
assert valor_do_kit(l5, "KIT_E") == 0x80000000

# k > 0x8000 -> NÃO entra no if -> k = w[9] = 0x9000
# retorno: 0x90000000
l6 = MockL("x\nx\nx\n600 KIT_F x x x x x x x 0x9000\n")
assert valor_do_kit(l6, "KIT_F") == 0x90000000

# k < 0x4000 -> NÃO entra no if -> k = w[9] = 0x3000
# retorno: 0x30000000
l7 = MockL("x\nx\nx\n700 KIT_G x x x x x x x 0x3000\n")
assert valor_do_kit(l7, "KIT_G") == 0x30000000

# Kit não encontrado -> k default 0x4000 -> retorno 0x40000000
l8 = MockL("x\nx\nx\n100 OUTRO_KIT x x x x x x x 0x5000\n")
assert valor_do_kit(l8, "KIT_NAO_EXISTE") == 0x40000000

# Lista vazia (só cabeçalhos) -> kit não encontrado -> default 0x40000000
l9 = MockL("x\nx\nx\n")
assert valor_do_kit(l9, "KIT_X") == 0x40000000

# Texto vazio -> splitlines() vazio -> loop não roda -> default 0x40000000
l10 = MockL("")
assert valor_do_kit(l10, "KIT_X") == 0x40000000

# Linha com len(w) <= 9 -> pula (continua) -> default 0x40000000
l11 = MockL("x\nx\nx\n100 KIT_H x x x x x x\n")
assert valor_do_kit(l11, "KIT_H") == 0x40000000

# Múltiplas linhas, pega a última que casa
# última: w[0]=222 (0xDE), w[9]=0x6000 -> k = 0x4000 | 0xDE = 0x40DE -> retorno 0x40DE0000
l12 = MockL("x\nx\nx\n111 KIT_M x x x x x x x 0x5000\n222 KIT_M x x x x x x x 0x6000\n")
assert valor_do_kit(l12, "KIT_M") == 0x40DE0000

# w[9] com prefixo 0x
# w[0]=333 (0x14D), w[9]=0x5000 -> k = 0x4000 | 0x14D = 0x414D -> retorno 0x414D0000
l13 = MockL("x\nx\nx\n333 KIT_N x x x x x x x 0x5000\n")
assert valor_do_kit(l13, "KIT_N") == 0x414D0000

print("CERTO")
