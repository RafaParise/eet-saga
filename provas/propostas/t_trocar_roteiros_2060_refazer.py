from funcao import refazer

# Caso comum: hoje != velho, todos com cabecalho/rodape, corpo(velho) aparece 1 vez em corpo(hoje)
assert refazer(b"SC\nprefixOLDsuffixSC\n", b"SC\nOLDSC\n", b"SC\nNEWSC\n") == b"SC\nprefixNEWsuffixSC\n"

# hoje == velho: devolve novo (linha 3-4)
assert refazer(b"SC\nigualSC\n", b"SC\nigualSC\n", b"SC\nnovoSC\n") == b"SC\nnovoSC\n"

# velho com corpo vazio: corpo(velho)=b"" aparece varias vezes -> None (linha 6)
assert refazer(b"SC\nalgoSC\n", b"SC\nSC\n", b"SC\nnovoSC\n") is None

# hoje sem cabecalho -> None (linha 6)
assert refazer(b"XC\ncorpoSC\n", b"SC\ncorpoSC\n", b"SC\nnovoSC\n") is None

# hoje sem rodape -> None (linha 6)
assert refazer(b"SC\ncorpoXC\n", b"SC\ncorpoSC\n", b"SC\nnovoSC\n") is None

# velho sem cabecalho -> None (linha 6)
assert refazer(b"SC\ncorpoSC\n", b"XC\ncorpoSC\n", b"SC\nnovoSC\n") is None

# novo sem cabecalho, mas hoje == velho: devolve novo direto (linha 3-4, sem validar novo)
assert refazer(b"SC\ncorpoSC\n", b"SC\ncorpoSC\n", b"XC\nnovoSC\n") == b"XC\nnovoSC\n"

# corpo(velho) nao aparece em corpo(hoje) -> None (linha 6, count == 0)
assert refazer(b"SC\nabcSC\n", b"SC\nxyzSC\n", b"SC\nnovoSC\n") is None

# corpo(velho) aparece 2 vezes em corpo(hoje) -> None (linha 6, count == 2)
assert refazer(b"SC\nOLDxxxOLDSC\n", b"SC\nOLDSC\n", b"SC\nNEWSC\n") is None

# Limite: corpo(velho) aparece exatamente 1 vez (ja coberto no caso comum)
# Limite: hoje == velho com corpo vazio
assert refazer(b"SC\nSC\n", b"SC\nSC\n", b"SC\nnovoSC\n") == b"SC\nnovoSC\n"

# Limite: novo com corpo vazio, hoje != velho
assert refazer(b"SC\nOLDSC\n", b"SC\nOLDSC\n", b"SC\nSC\n") == b"SC\nSC\n"

print("CERTO")
