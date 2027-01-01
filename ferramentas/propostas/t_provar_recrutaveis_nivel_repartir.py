from funcao import repartir


class P:
    def __init__(self, nome):
        self.nome = nome


def nomes(grupos):
    return [[p.nome for p in g] for g in grupos]


# caso comum: nomes diferentes, preenche grupos de 5
assert nomes(repartir([P("a"), P("b"), P("c"), P("d"), P("e")])) == [["a", "b", "c", "d", "e"]]

# 6 itens: 5 no primeiro grupo, 1 no segundo
r = repartir([P("a"), P("b"), P("c"), P("d"), P("e"), P("f")])
assert len(r) == 2
assert len(r[0]) == 5
assert len(r[1]) == 1

# lista vazia
assert repartir([]) == []

# nomes repetidos: mesma pessoa nao entra no mesmo grupo
r = repartir([P("x"), P("x"), P("x")])
assert len(r) == 3
assert all(len(g) == 1 for g in r)

# limite exato: 5 itens no grupo
r = repartir([P("a"), P("b"), P("c"), P("d"), P("e")])
assert len(r) == 1 and len(r[0]) == 5

# limite +1: 6 itens força novo grupo
r = repartir([P("a"), P("b"), P("c"), P("d"), P("e"), P("f")])
assert len(r) == 2

# nomes iguais em grupos diferentes (preenche grupo existente se couber e nome nao repetido)
r = repartir([P("a"), P("b"), P("a"), P("c"), P("b"), P("d")])
# grupos: [a,b], [a,c,b,d] -> nao, logica: primeiro a vai grupo 0, b grupo 0, segundo a nao pode grupo 0 -> grupo 1, c grupo 0, segundo b nao pode grupo 0 -> grupo 1, d grupo 0
assert len(r) == 2
assert nomes(r)[0] == ["a", "b", "c", "d"]
assert nomes(r)[1] == ["a", "b"]

# objeto sem atributo nome: nao falha se out vazio (next nao avalia q.nome)
r = repartir([object()])
assert len(r) == 1 and len(r[0]) == 1

print("CERTO")
