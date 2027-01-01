from funcao import travas


class MockLer:
    def __init__(self, kitlist=b"", itemexcl=b""):
        self._kitlist = kitlist
        self._itemexcl = itemexcl

    def ler(self, nome, ext):
        if nome == "kitlist":
            return self._kitlist
        if nome == "itemexcl":
            return self._itemexcl
        return b""


# Caso comum: kitlist com UNUSABLE na linha 2 (índice 2, pois [2:] pula 2 linhas), itemexcl com itens
# Header: KIT UNUSABLE COL3 -> UNUSABLE no índice 1, col = 2
# Dados: KIT1 NOME 0x10 -> z[1]=NOME (chave), z[2]=0x10 (valor)
kitlist_comum = (
    b"2DA V1.0\n"
    b"COL_COUNT\n"
    b"KIT UNUSABLE COL3\n"
    b"KIT1 NOME1 0x10\n"
    b"KIT2 NOME2 25\n"
    b"KIT3 NOME3 0xFF\n"
)
itemexcl_comum = (
    b"2DA V1.0\n"
    b"COL_COUNT\n"
    b"COL1 COL2\n"
    b"ITEM1 EXTRA\n"
    b"ITEM2 EXTRA\n"
)
l = MockLer(kitlist_comum, itemexcl_comum)
resultado = travas(l)
assert resultado[0] == {"NOME1": 0x10, "NOME2": 25, "NOME3": 0xFF}
assert resultado[1] == {"item1", "item2"}

# kitlist sem linhas de dados (só cabeçalhos, UNUSABLE presente)
kitlist_vazio = b"2DA V1.0\nCOL_COUNT\nKIT UNUSABLE COL3\n"
itemexcl_vazio = b"2DA V1.0\nCOL_COUNT\nCOL1 COL2\n"
l = MockLer(kitlist_vazio, itemexcl_vazio)
resultado = travas(l)
assert resultado[0] == {}
assert resultado[1] == set()

# itemexcl vazio (só cabeçalhos)
itemexcl_vazio2 = b"2DA V1.0\nCOL_COUNT\nCOL1 COL2\n"
l = MockLer(kitlist_comum, itemexcl_vazio2)
resultado = travas(l)
assert resultado[0] == {"NOME1": 0x10, "NOME2": 25, "NOME3": 0xFF}
assert resultado[1] == set()

# Linha com len(z) == col (não entra no dict) - col = index(UNUSABLE)+1 = 2
# z = ["KIT4", "NOME", "0x10"] -> len=3, col=2 -> entra, mas z[1]="NOME", z[2]="0x10"
# Para len(z) == col, precisamos: KIT4 NOME (len=2, col=2)
kitlist_limite = (
    b"2DA V1.0\n"
    b"COL_COUNT\n"
    b"KIT UNUSABLE COL3\n"
    b"KIT4 NOME\n"
)
l = MockLer(kitlist_limite, itemexcl_vazio)
resultado = travas(l)
assert resultado[0] == {}

# Linha com len(z) > col mas valor inválido (não casa regex)
kitlist_invalido = (
    b"2DA V1.0\n"
    b"COL_COUNT\n"
    b"KIT UNUSABLE COL3\n"
    b"KIT5 NOME INVALIDO\n"
)
l = MockLer(kitlist_invalido, itemexcl_vazio)
resultado = travas(l)
assert resultado[0] == {}

# Valor hexadecimal limite: 0x0 e 0xFFFFFFFF
kitlist_hex_limite = (
    b"2DA V1.0\n"
    b"COL_COUNT\n"
    b"KIT UNUSABLE COL3\n"
    b"KIT_MIN NOME 0x0\n"
    b"KIT_MAX NOME 0xFFFFFFFF\n"
)
l = MockLer(kitlist_hex_limite, itemexcl_vazio)
resultado = travas(l)
assert resultado[0] == {"NOME": 0xFFFFFFFF}  # KIT_MAX sobrescreve KIT_MIN (mesma chave)

# Valor decimal limite: 0 e 4294967295 (0xFFFFFFFF)
kitlist_dec_limite = (
    b"2DA V1.0\n"
    b"COL_COUNT\n"
    b"KIT UNUSABLE COL3\n"
    b"KIT_DMIN NOME 0\n"
    b"KIT_DMAX NOME 4294967295\n"
)
l = MockLer(kitlist_dec_limite, itemexcl_vazio)
resultado = travas(l)
assert resultado[0] == {"NOME": 4294967295}

# UNUSABLE na primeira coluna (col = 0+1 = 1)
# Header: UNUSABLE KIT COL3 -> UNUSABLE no índice 0, col = 1
# Dados: 0x10 KIT1 VAL -> z[1]="KIT1" (chave), z[1]="KIT1" (valor) -> int("KIT1", 0) falha
# Precisamos: VALOR CHAVE -> z[1]=CHAVE, z[1]=VALOR (mesmo índice!)
# Como col=1, z[col] = z[1] = CHAVE, não o valor numérico
# O código usa z[1] como chave e z[col] como valor. Se col=1, ambos são z[1].
# Isso causaria ValueError ao tentar int("KIT1", 0).
# Vamos testar com um valor numérico na posição 1:
kitlist_unusable_primeiro = (
    b"2DA V1.0\n"
    b"COL_COUNT\n"
    b"UNUSABLE KIT COL3\n"
    b"0x10 0x20 VAL\n"
)
l = MockLer(kitlist_unusable_primeiro, itemexcl_vazio)
resultado = travas(l)
# z = ["0x10", "0x20", "VAL"], col=1, z[1]="0x20" (chave), z[1]="0x20" (valor)
assert resultado[0] == {"0x20": 0x20}

# itemexcl: múltiplas linhas, minúsculas
itemexcl_multi = (
    b"2DA V1.0\n"
    b"COL_COUNT\n"
    b"COL1 COL2\n"
    b"ITEM_A EXTRA\n"
    b"ITEM_B EXTRA\n"
    b"ITEM_C EXTRA\n"
)
l = MockLer(kitlist_vazio, itemexcl_multi)
resultado = travas(l)
assert resultado[1] == {"item_a", "item_b", "item_c"}

# Entrada sem UNUSABLE na header: index() levanta ValueError (comportamento atual)
kitlist_sem_unusable = (
    b"2DA V1.0\n"
    b"COL_COUNT\n"
    b"KIT COL3\n"
    b"KIT1 VAL\n"
)
l = MockLer(kitlist_sem_unusable, itemexcl_vazio)
try:
    travas(l)
    assert False, "esperava ValueError"
except ValueError:
    pass

print("CERTO")
