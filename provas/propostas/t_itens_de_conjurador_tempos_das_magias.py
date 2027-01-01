from funcao import tempos_das_magias


class MockL:
    def __init__(self, nomes, dados, textos):
        self._nomes = nomes
        self._dados = dados
        self._textos = textos

    def nomes(self, tipo):
        return self._nomes.get(tipo, [])

    def ler(self, nome, tipo):
        return self._dados.get((nome, tipo), b"")

    def txt(self, ref):
        return self._textos.get(ref, "")


def make_spl(nome, circulo, offset_formas, q, formas, tem_nome=True, tem_desc=True, tamanho=0x100):
    d = bytearray(tamanho)
    d[:4] = b"SPL "
    # struct.pack_into("<i", d, 8, 1 if tem_nome else 0)
    val = 1 if tem_nome else 0
    d[8:12] = val.to_bytes(4, "little", signed=True)
    # struct.pack_into("<i", d, 0x50, 2 if tem_desc else 0)
    val = 2 if tem_desc else 0
    d[0x50:0x54] = val.to_bytes(4, "little", signed=True)
    # struct.pack_into("<IH", d, 0x64, offset_formas, q)
    d[0x64:0x68] = offset_formas.to_bytes(4, "little")
    d[0x68:0x6A] = q.to_bytes(2, "little")
    for i, (lv, t) in enumerate(formas):
        pos = offset_formas + 0x28 * i + 0x10
        d[pos:pos+2] = lv.to_bytes(2, "little")
        d[pos+2:pos+4] = t.to_bytes(2, "little")
    # struct.pack_into("<I", d, 0x34, circulo)
    d[0x34:0x38] = circulo.to_bytes(4, "little")
    return bytes(d)


# 1. Caso comum: magia válida, círculo 3, nível 5, tempo 7
l1 = MockL(
    {"spl": ["SPWI301"]},
    {("SPWI301", "spl"): make_spl("SPWI301", 3, 0x80, 2, [(1, 5), (5, 7)])},
    {1: "Fireball", 2: "A fire spell"}
)
assert tempos_das_magias(l1, "SPWI", 5) == [[], [], [7], [], [], [], [], [], []]

# 2. Lista vazia: nenhum arquivo spl
l2 = MockL({"spl": []}, {}, {})
assert tempos_das_magias(l2, "SPWI", 5) == [[], [], [], [], [], [], [], [], []]

# 3. Texto vazio: nome ou descrição ausente -> pula
l3 = MockL(
    {"spl": ["SPWI101"]},
    {("SPWI101", "spl"): make_spl("SPWI101", 1, 0x80, 1, [(1, 3)], tem_nome=False)},
    {2: "Desc"}
)
assert tempos_das_magias(l3, "SPWI", 5) == [[], [], [], [], [], [], [], [], []]

# 4. Limite círculo: 1 (mínimo) e 9 (máximo)
l4a = MockL(
    {"spl": ["SPWI101"]},
    {("SPWI101", "spl"): make_spl("SPWI101", 1, 0x80, 1, [(1, 4)])},
    {1: "N", 2: "D"}
)
assert tempos_das_magias(l4a, "SPWI", 5) == [[4], [], [], [], [], [], [], [], []]

l4b = MockL(
    {"spl": ["SPWI901"]},
    {("SPWI901", "spl"): make_spl("SPWI901", 9, 0x80, 1, [(1, 6)])},
    {1: "N", 2: "D"}
)
assert tempos_das_magias(l4b, "SPWI", 5) == [[], [], [], [], [], [], [], [], [6]]

# 5. Círculo fora do intervalo (0 e 10) -> ignorado
l5 = MockL(
    {"spl": ["SPWI001", "SPWI1001"]},
    {
        ("SPWI001", "spl"): make_spl("SPWI001", 0, 0x80, 1, [(1, 2)]),
        ("SPWI1001", "spl"): make_spl("SPWI1001", 10, 0x80, 1, [(1, 3)]),
    },
    {1: "N", 2: "D"}
)
assert tempos_das_magias(l5, "SPWI", 5) == [[], [], [], [], [], [], [], [], []]

# 6. Regex não casa (prefixo errado) -> pula
l6 = MockL(
    {"spl": ["SPPR101"]},
    {("SPPR101", "spl"): make_spl("SPPR101", 1, 0x80, 1, [(1, 5)])},
    {1: "N", 2: "D"}
)
assert tempos_das_magias(l6, "SPWI", 5) == [[], [], [], [], [], [], [], [], []]

# 7. Arquivo sem header SPL ou curto -> pula
l7 = MockL(
    {"spl": ["SPWI101"]},
    {("SPWI101", "spl"): b"XXXX" + b"\x00" * 100},
    {1: "N", 2: "D"}
)
assert tempos_das_magias(l7, "SPWI", 5) == [[], [], [], [], [], [], [], [], []]

# 8. serve vazio -> fallback para primeira forma
l8 = MockL(
    {"spl": ["SPWI201"]},
    {("SPWI201", "spl"): make_spl("SPWI201", 2, 0x80, 2, [(5, 8), (9, 9)])},
    {1: "N", 2: "D"}
)
# nível=1, max(nivel,1)=1, nenhuma forma com lv<=1 -> usa primeira forma (lv=5, t=8)
assert tempos_das_magias(l8, "SPWI", 1) == [[], [8], [], [], [], [], [], [], []]

# 9. Tempo > 10 -> teto em 10 (min(10, serve[-1]))
l9 = MockL(
    {"spl": ["SPWI401"]},
    {("SPWI401", "spl"): make_spl("SPWI401", 4, 0x80, 1, [(1, 15)])},
    {1: "N", 2: "D"}
)
assert tempos_das_magias(l9, "SPWI", 5) == [[], [], [], [10], [], [], [], [], []]

# 10. Múltiplas magias no mesmo círculo -> ambas entram
l10 = MockL(
    {"spl": ["SPWI301", "SPWI302"]},
    {
        ("SPWI301", "spl"): make_spl("SPWI301", 3, 0x80, 1, [(1, 3)]),
        ("SPWI302", "spl"): make_spl("SPWI302", 3, 0x80, 1, [(1, 6)]),
    },
    {1: "N", 2: "D"}
)
assert tempos_das_magias(l10, "SPWI", 5) == [[], [], [3, 6], [], [], [], [], [], []]

# 11. Nível exato no limite da forma (lv == nivel)
l11 = MockL(
    {"spl": ["SPWI501"]},
    {("SPWI501", "spl"): make_spl("SPWI501", 5, 0x80, 2, [(3, 4), (5, 9)])},
    {1: "N", 2: "D"}
)
# nivel=5, max=5, formas com lv<=5: ambas -> serve[-1] = 9
assert tempos_das_magias(l11, "SPWI", 5) == [[], [], [], [], [9], [], [], [], []]

# 12. Um a menos no nível (lv = nivel+1 não entra, pega anterior)
l12 = MockL(
    {"spl": ["SPWI501"]},
    {("SPWI501", "spl"): make_spl("SPWI501", 5, 0x80, 2, [(3, 4), (6, 9)])},
    {1: "N", 2: "D"}
)
# nivel=5, max=5, apenas lv=3 entra -> serve[-1] = 4
assert tempos_das_magias(l12, "SPWI", 5) == [[], [], [], [], [4], [], [], [], []]

# 13. Um a mais no círculo (circulo=9+1=10 ignorado, 9 entra)
l13 = MockL(
    {"spl": ["SPWI901", "SPWI1001"]},
    {
        ("SPWI901", "spl"): make_spl("SPWI901", 9, 0x80, 1, [(1, 5)]),
        ("SPWI1001", "spl"): make_spl("SPWI1001", 10, 0x80, 1, [(1, 6)]),
    },
    {1: "N", 2: "D"}
)
assert tempos_das_magias(l13, "SPWI", 5) == [[], [], [], [], [], [], [], [], [5]]

print("CERTO")
