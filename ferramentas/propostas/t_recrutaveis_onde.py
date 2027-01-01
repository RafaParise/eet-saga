from funcao import onde

# Caso comum: EET + BGEE + BG2EE -> BG1+BG2
assert onde({"jogos": ["EET", "BGEE", "BG2EE"]}) == "BG1+BG2"

# EET + SoD + BG2EE -> BG1+BG2
assert onde({"jogos": ["EET", "SoD", "BG2EE"]}) == "BG1+BG2"

# EET + BGEE (sem BG2EE) -> BG1
assert onde({"jogos": ["EET", "BGEE"]}) == "BG1"

# EET + SoD (sem BG2EE) -> BG1
assert onde({"jogos": ["EET", "SoD"]}) == "BG1"

# EET apenas (sem BGEE, sem SoD) -> BG2
assert onde({"jogos": ["EET"]}) == "BG2"

# EET + BG2EE apenas (sem BGEE, sem SoD) -> BG2
assert onde({"jogos": ["EET", "BG2EE"]}) == "BG2"

# Sem EET -> IWD
assert onde({"jogos": ["BGEE", "BG2EE"]}) == "IWD"

# Lista vazia -> IWD (EET nao esta)
assert onde({"jogos": []}) == "IWD"

# Limite: BGEE presente (valor exato), SoD ausente
assert onde({"jogos": ["EET", "BGEE"]}) == "BG1"

# Limite: SoD presente (valor exato), BGEE ausente
assert onde({"jogos": ["EET", "SoD"]}) == "BG1"

# Limite: BG2EE presente (valor exato)
assert onde({"jogos": ["EET", "BGEE", "BG2EE"]}) == "BG1+BG2"

# Limite: BG2EE ausente (um a menos que o caso BG1+BG2)
assert onde({"jogos": ["EET", "BGEE"]}) == "BG1"

# os três juntos: as duas partes
assert onde({"jogos": ["EET", "BGEE", "BG2EE"]}) == "BG1+BG2"

print("CERTO")
