from funcao import pode

def item(nome, grupos, ha, sozinho):
    return {"nome": nome, "grupos": grupos, "ha": ha, "sozinho": sozinho}

def pessoa(veste):
    return type("P", (), {"veste": veste})()

# 1. x is None -> True
assert pode(None, None, 0, {}, 0) is True

# 2. x["grupos"] & fora truthy -> False
x = item("a", 0b10, 1, False)
assert pode(x, None, 0, {}, 0b10) is False

# 3. x["grupos"] & fora falsy (no common bits) -> continues
x = item("a", 0b01, 1, False)
assert pode(x, None, 0, {}, 0b10) is not False

# 4. usados.get(x["nome"], 0) >= x["ha"] -> False (boundary: equal)
x = item("a", 0, 5, False)
assert pode(x, None, 0, {"a": 5}, 0) is False

# 5. usados.get(x["nome"], 0) >= x["ha"] -> False (boundary: greater)
x = item("a", 0, 5, False)
assert pode(x, None, 0, {"a": 6}, 0) is False

# 6. usados.get(x["nome"], 0) < x["ha"] -> continues (boundary: one less)
x = item("a", 0, 5, False)
assert pode(x, None, 0, {"a": 4}, 0) is not False

# 7. usados.get(x["nome"], 0) missing key -> 0 < ha -> continues
x = item("a", 0, 5, False)
assert pode(x, None, 0, {}, 0) is not False

# 8. x["sozinho"] is False -> True (regardless of other items)
x = item("a", 0, 1, False)
p = pessoa([item("b", 0, 1, True), item("c", 0, 1, True)])
assert pode(x, p, 0, {}, 0) is True

# 9. x["sozinho"] is True, no other sozinho in p.veste -> True
x = item("a", 0, 1, True)
p = pessoa([item("b", 0, 1, False), item("c", 0, 1, False)])
assert pode(x, p, 0, {}, 0) is True

# 10. x["sozinho"] is True, other sozinho at different lugar (index 1) -> False
x = item("a", 0, 1, True)
p = pessoa([item("b", 0, 1, False), item("c", 0, 1, True)])
assert pode(x, p, 0, {}, 0) is False

# 11. x["sozinho"] is True, other sozinho at same lugar (excluded by i != lugar) -> True
x = item("a", 0, 1, True)
p = pessoa([x, item("c", 0, 1, False)])
assert pode(x, p, 0, {}, 0) is True

# 12. x["sozinho"] is True, other sozinho at different index -> False
x = item("a", 0, 1, True)
p = pessoa([item("b", 0, 1, True), x])
assert pode(x, p, 1, {}, 0) is False

# 13. p.veste has None entries (y and y["sozinho"] guards)
x = item("a", 0, 1, True)
p = pessoa([None, item("b", 0, 1, True)])
assert pode(x, p, 0, {}, 0) is False

# 14. p.veste empty -> no other sozinho -> True
x = item("a", 0, 1, True)
p = pessoa([])
assert pode(x, p, 0, {}, 0) is True

# 15. Combined: grupos & fora fails first, before usados check
x = item("a", 0b10, 1, False)
assert pode(x, None, 0, {"a": 100}, 0b10) is False

print("CERTO")
