from funcao import sem_filho


class MockL:
    def __init__(self, nomes_spl, nomes_itm, ler_map):
        self._nomes = {"spl": nomes_spl, "itm": nomes_itm}
        self._ler = ler_map

    def nomes(self, tipo):
        return self._nomes.get(tipo, [])

    def ler(self, nome, tipo):
        return self._ler.get((nome, tipo), b"")


def make_spl(op=333, recurso=b"", tamanho=0xB0):
    b = bytearray(tamanho)
    b[0x6A:0x6E] = (0x72).to_bytes(4, "little")
    b[0x72:0x74] = op.to_bytes(2, "little")
    b[0x76:0x7A] = (0).to_bytes(4, "little", signed=True)
    b[0x7A:0x7E] = (0).to_bytes(4, "little")
    b[0x82:0x86] = (0).to_bytes(4, "little")
    b[0x86] = 0
    b[0x87] = 0
    if recurso:
        b[0x86:0x86+len(recurso)] = recurso
    return bytes(b)


# 1. Caso comum: efeito 333 com recurso que nao existe em spl
l1 = MockL(
    nomes_spl=["spell01", "spell02"],
    nomes_itm=[],
    ler_map={("spell01", "spl"): make_spl(recurso=b"child01"), ("spell02", "spl"): b""}
)
assert sem_filho(l1) == [("spell01", "child01")]

# 2. Lista vazia de spl
l2 = MockL(nomes_spl=[], nomes_itm=[], ler_map={})
assert sem_filho(l2) == []

# 3. spl vazio (ler retorna b"")
l3 = MockL(nomes_spl=["empty"], nomes_itm=[], ler_map={("empty", "spl"): b""})
assert sem_filho(l3) == []

# 4. Tamanho minimo para 1 efeito: 0xA2 (fo=0x72 + 0x30)
b_exact = bytearray(0xA2)
b_exact[0x6A:0x6E] = (0x72).to_bytes(4, "little")
b_exact[0x72:0x74] = (333).to_bytes(2, "little")
b_exact[0x86:0x8E] = b"exactb\0\0"
l4 = MockL(nomes_spl=["exact"], nomes_itm=[], ler_map={("exact", "spl"): bytes(b_exact)})
assert sem_filho(l4) == [("exact", "exactb")]

# 5. Tamanho 0xA1 (um a menos que 0xA2 - nao entra no loop)
b_small = bytearray(0xA1)
b_small[0x6A:0x6E] = (0x72).to_bytes(4, "little")
b_small[0x72:0x74] = (333).to_bytes(2, "little")
b_small[0x86:0x8E] = b"smallb\0\0"
l5 = MockL(nomes_spl=["small"], nomes_itm=[], ler_map={("small", "spl"): bytes(b_small)})
assert sem_filho(l5) == []

# 6. Tamanho 0xA3 (um a mais que 0xA2)
b_big = bytearray(0xA3)
b_big[0x6A:0x6E] = (0x72).to_bytes(4, "little")
b_big[0x72:0x74] = (333).to_bytes(2, "little")
b_big[0x86:0x8E] = b"bigb\0\0\0"
l6 = MockL(nomes_spl=["big"], nomes_itm=[], ler_map={("big", "spl"): bytes(b_big)})
assert sem_filho(l6) == [("big", "bigb")]

# 7. Efeito com op != 333 (nao entra no if op == 333)
l7 = MockL(nomes_spl=["other"], nomes_itm=[], ler_map={("other", "spl"): make_spl(op=123)})
assert sem_filho(l7) == []

# 8. Efeito com op = 332 (limite inferior)
l8 = MockL(nomes_spl=["op332"], nomes_itm=[], ler_map={("op332", "spl"): make_spl(op=332)})
assert sem_filho(l8) == []

# 9. Efeito com op = 334 (limite superior)
l9 = MockL(nomes_spl=["op334"], nomes_itm=[], ler_map={("op334", "spl"): make_spl(op=334)})
assert sem_filho(l9) == []

# 10. Recurso vazio -> filho usa nome[:7] + "b"
l10 = MockL(nomes_spl=["longname"], nomes_itm=[], ler_map={("longname", "spl"): make_spl(recurso=b"")})
assert sem_filho(l10) == [("longname", "longnamb")]

# 11. Recurso existe em tem (nao entra no if f not in tem)
l11 = MockL(
    nomes_spl=["parent", "child01"],
    nomes_itm=[],
    ler_map={("parent", "spl"): make_spl(recurso=b"child01"), ("child01", "spl"): b""}
)
assert sem_filho(l11) == []

# 12. Item (itm) com efeito 333
l12 = MockL(
    nomes_spl=["spell01"],
    nomes_itm=["item01"],
    ler_map={("spell01", "spl"): b"", ("item01", "itm"): make_spl(recurso=b"missing")}
)
assert sem_filho(l12) == [("item01", "missing")]

# 13. Multiplos efeitos 333 no mesmo arquivo
# Need len(b) - 0x2F > fo + 0x30 = 0x72 + 0x30 = 0xA2
# So len(b) > 0xA2 + 0x2F = 0xD1 = 209
# Effect 1 at o=0x72, resource at 0x86
# Effect 2 at o=0xA2, resource at 0xB6
b_multi = bytearray(0xE0)
b_multi[0x6A:0x6E] = (0x72).to_bytes(4, "little")
b_multi[0x72:0x74] = (333).to_bytes(2, "little")
b_multi[0x76:0x7A] = (0).to_bytes(4, "little", signed=True)
b_multi[0x7A:0x7E] = (0).to_bytes(4, "little")
b_multi[0x82:0x86] = (0).to_bytes(4, "little")
b_multi[0x86:0x8E] = b"child1"
b_multi[0xA2:0xA4] = (333).to_bytes(2, "little")
b_multi[0xA6:0xAA] = (0).to_bytes(4, "little", signed=True)
b_multi[0xAA:0xAE] = (0).to_bytes(4, "little")
b_multi[0xB2:0xB6] = (0).to_bytes(4, "little")
b_multi[0xB6:0xBE] = b"child2"
l13 = MockL(nomes_spl=["multi"], nomes_itm=[], ler_map={("multi", "spl"): bytes(b_multi)})
assert sem_filho(l13) == [("multi", "child1"), ("multi", "child2")]

# 14. Ordem alfabetica do sorted - recurso define o filho
l14 = MockL(
    nomes_spl=["zebra", "alpha"],
    nomes_itm=[],
    ler_map={("zebra", "spl"): make_spl(recurso=b"z"), ("alpha", "spl"): make_spl(recurso=b"a")}
)
assert sem_filho(l14) == [("alpha", "a"), ("zebra", "z")]

# 15. itm vazio na lista mas spl tem
l15 = MockL(nomes_spl=["onlyspl"], nomes_itm=["emptyitm"], ler_map={("onlyspl", "spl"): make_spl(recurso=b"kid"), ("emptyitm", "itm"): b""})
assert sem_filho(l15) == [("onlyspl", "kid")]

print("CERTO")
