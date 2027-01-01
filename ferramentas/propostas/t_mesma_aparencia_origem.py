from funcao import origem

# Caso comum: nome encontrado em registros
assert origem("spell1", {"BG2": ["spell1", "spell2"]}, {}, {}) == "BG2"

# Registros vazio
assert origem("qualquer", {}, {}, {}) == "mod"

# do_bg2: valor começa com "25" -> ToB
assert origem("itemX", {}, {"itemX": "25ABC"}, {}) == "ToB"

# do_bg2: valor NÃO começa com "25" -> BG2 (limite: "24" e "26")
assert origem("itemY", {}, {"itemY": "24XYZ"}, {}) == "BG2"
assert origem("itemZ", {}, {"itemZ": "26XYZ"}, {}) == "BG2"

# do_bg1: nome começa com "bd" -> SoD
assert origem("bd123", {}, {}, {"bd123", "bd456"}) == "SoD"

# do_bg1: nome NÃO começa com "bd" -> BG1 (limite: "bc" e "be")
assert origem("bc123", {}, {}, {"bc123"}) == "BG1"
assert origem("be123", {}, {}, {"be123"}) == "BG1"

# Nenhum dicionário tem o nome -> mod
assert origem("inexistente", {}, {}, {}) == "mod"

# Ordem de prioridade: registros > do_bg2 > do_bg1
assert origem("comum", {"BG1": ["comum"]}, {"comum": "25XXX"}, {"comum"}) == "BG1"
assert origem("so_bg2", {}, {"so_bg2": "25XXX"}, {"so_bg2"}) == "ToB"
assert origem("so_bg1", {}, {}, {"so_bg1"}) == "BG1"

print("CERTO")
