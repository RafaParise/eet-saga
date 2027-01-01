from funcao import conjurar

# Caso comum: mago com vários efeitos
r = conjurar([
    {"op": 42, "p1": 2, "p2": 0},      # dobra níveis 1-2
    {"op": 42, "p1": 3, "p2": 512},    # dobra nível 3 (DOBRA_SO_O_NIVEL)
    {"op": 42, "p1": 1, "p2": 5},      # mais: bits 0 e 2 setados -> indices 0,2
    {"op": 49, "p1": 2, "p2": 0},      # sab_mais += 2
    {"op": 49, "p1": 18, "p2": 1},     # sab = 18
    {"op": 189, "p1": 5, "p2": 1},     # tempo.append((1, 5))
    {"op": 191, "p1": 3, "p2": 0},     # nivel += 3 (div=0 para mago)
    {"op": 60, "p1": 10, "p2": 0},     # falha += 10 (b=div=0)
    {"op": 60, "p1": 95, "p2": 3},     # falha += 95 -> 100 (cap, b=div+3=3)
    {"op": 145, "p1": 0, "p2": 0},     # impede = True (b=div=0)
    {"op": 188, "p1": 0, "p2": 1},     # aura = True (b truthy)
], "mago")
assert r["dobra"] == {1, 2, 3}
assert r["mais"] == [1, 0, 1, 0, 0, 0, 0, 0, 0]
assert r["sab_mais"] == 2
assert r["sab"] == 18
assert r["tempo"] == [(1, 5)]
assert r["nivel"] == 3
assert r["falha"] == 100
assert r["impede"] is True
assert r["aura"] is True

# Lista vazia
r = conjurar([], "mago")
assert r["dobra"] == set()
assert r["mais"] == [0] * 9
assert r["sab_mais"] == 0
assert r["sab"] is None
assert r["tempo"] == []
assert r["nivel"] == 0
assert r["falha"] == 0
assert r["impede"] is False
assert r["aura"] is False

# Limites do op 42/62 (div=0 mago): b == 0 vs b & 512 vs else
# b == 0 exato
r = conjurar([{"op": 42, "p1": 5, "p2": 0}], "mago")
assert r["dobra"] == {1, 2, 3, 4, 5}
# b == 511 (um a menos que 512) -> cai no else
r = conjurar([{"op": 42, "p1": 1, "p2": 511}], "mago")
assert r["mais"] == [1, 1, 1, 1, 1, 1, 1, 1, 1]  # todos bits 0-8 setados em 511
# b == 512 exato -> b & DOBRA_SO_O_NIVEL verdadeiro
r = conjurar([{"op": 42, "p1": 7, "p2": 512}], "mago")
assert r["dobra"] == {7}
# b == 513 (um a mais) -> b & 512 verdadeiro (513 & 512 = 512)
r = conjurar([{"op": 42, "p1": 7, "p2": 513}], "mago")
assert r["dobra"] == {7}

# op 49: b == 0 vs b == 1
r = conjurar([{"op": 49, "p1": 3, "p2": 0}], "mago")
assert r["sab_mais"] == 3
assert r["sab"] is None
r = conjurar([{"op": 49, "p1": 15, "p2": 1}], "mago")
assert r["sab_mais"] == 0
assert r["sab"] == 15
# b == -1 (um a menos que 0) -> não entra em nenhum if
r = conjurar([{"op": 49, "p1": 99, "p2": -1}], "mago")
assert r["sab_mais"] == 0
assert r["sab"] is None
# b == 2 (um a mais que 1) -> não entra
r = conjurar([{"op": 49, "p1": 99, "p2": 2}], "mago")
assert r["sab_mais"] == 0
assert r["sab"] is None

# op 189: b in (0, 1, 2) - limites
for b_val in (0, 1, 2):
    r = conjurar([{"op": 189, "p1": 10, "p2": b_val}], "mago")
    assert r["tempo"] == [(b_val, 10)]
# b == -1 (um a menos que 0)
r = conjurar([{"op": 189, "p1": 10, "p2": -1}], "mago")
assert r["tempo"] == []
# b == 3 (um a mais que 2)
r = conjurar([{"op": 189, "p1": 10, "p2": 3}], "mago")
assert r["tempo"] == []

# op 191: b == div (div=0 para mago)
r = conjurar([{"op": 191, "p1": 4, "p2": 0}], "mago")
assert r["nivel"] == 4
# b == -1 (um a menos)
r = conjurar([{"op": 191, "p1": 4, "p2": -1}], "mago")
assert r["nivel"] == 0
# b == 1 (um a mais)
r = conjurar([{"op": 191, "p1": 4, "p2": 1}], "mago")
assert r["nivel"] == 0

# op 60: b in (div, div+3) -> (0, 3) para mago
r = conjurar([{"op": 60, "p1": 20, "p2": 0}], "mago")
assert r["falha"] == 20
r = conjurar([{"op": 60, "p1": 20, "p2": 3}], "mago")
assert r["falha"] == 20
# b == -1 (um a menos que div=0)
r = conjurar([{"op": 60, "p1": 20, "p2": -1}], "mago")
assert r["falha"] == 0
# b == 4 (um a mais que div+3=3)
r = conjurar([{"op": 60, "p1": 20, "p2": 4}], "mago")
assert r["falha"] == 0
# cap em 100
r = conjurar([{"op": 60, "p1": 60, "p2": 0}, {"op": 60, "p1": 50, "p2": 3}], "mago")
assert r["falha"] == 100

# op 145: b in (div, 3) -> (0, 3) para mago
r = conjurar([{"op": 145, "p1": 0, "p2": 0}], "mago")
assert r["impede"] is True
r = conjurar([{"op": 145, "p1": 0, "p2": 3}], "mago")
assert r["impede"] is True
# b == -1
r = conjurar([{"op": 145, "p1": 0, "p2": -1}], "mago")
assert r["impede"] is False
# b == 4
r = conjurar([{"op": 145, "p1": 0, "p2": 4}], "mago")
assert r["impede"] is False

# op 188: b truthy
r = conjurar([{"op": 188, "p1": 0, "p2": 1}], "mago")
assert r["aura"] is True
r = conjurar([{"op": 188, "p1": 0, "p2": -5}], "mago")
assert r["aura"] is True
# b == 0 (falsy)
r = conjurar([{"op": 188, "p1": 0, "p2": 0}], "mago")
assert r["aura"] is False

# Testar com clerigo (div=1) para cobrir o outro ramo do op 42/62
r = conjurar([
    {"op": 62, "p1": 2, "p2": 0},      # dobra 1-2 (op 62 porque div=1)
    {"op": 62, "p1": 3, "p2": 512},    # dobra 3
    {"op": 62, "p1": 1, "p2": 1},      # mais bit 0
    {"op": 191, "p1": 2, "p2": 1},     # nivel (b=div=1)
    {"op": 60, "p1": 10, "p2": 1},     # falha (b=div=1)
    {"op": 60, "p1": 10, "p2": 4},     # falha (b=div+3=4)
    {"op": 145, "p1": 0, "p2": 1},     # impede (b=div=1)
    {"op": 145, "p1": 0, "p2": 3},     # impede (b=3)
], "clerigo")
assert r["dobra"] == {1, 2, 3}
assert r["mais"] == [1, 0, 0, 0, 0, 0, 0, 0, 0]
assert r["nivel"] == 2
assert r["falha"] == 20
assert r["impede"] is True

# Limites clerigo (div=1): op 191 b==1, op 60 b in (1,4), op 145 b in (1,3)
r = conjurar([{"op": 191, "p1": 1, "p2": 1}], "clerigo")
assert r["nivel"] == 1
r = conjurar([{"op": 191, "p1": 1, "p2": 0}], "clerigo")  # um a menos
assert r["nivel"] == 0
r = conjurar([{"op": 191, "p1": 1, "p2": 2}], "clerigo")  # um a mais
assert r["nivel"] == 0

r = conjurar([{"op": 60, "p1": 5, "p2": 1}], "clerigo")
assert r["falha"] == 5
r = conjurar([{"op": 60, "p1": 5, "p2": 4}], "clerigo")
assert r["falha"] == 5
r = conjurar([{"op": 60, "p1": 5, "p2": 0}], "clerigo")  # um a menos que div
assert r["falha"] == 0
r = conjurar([{"op": 60, "p1": 5, "p2": 5}], "clerigo")  # um a mais que div+3
assert r["falha"] == 0

r = conjurar([{"op": 145, "p1": 0, "p2": 1}], "clerigo")
assert r["impede"] is True
r = conjurar([{"op": 145, "p1": 0, "p2": 3}], "clerigo")
assert r["impede"] is True
r = conjurar([{"op": 145, "p1": 0, "p2": 0}], "clerigo")  # um a menos
assert r["impede"] is False
r = conjurar([{"op": 145, "p1": 0, "p2": 4}], "clerigo")  # um a mais
assert r["impede"] is False

print("CERTO")
