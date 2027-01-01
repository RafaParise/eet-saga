from funcao import vale

# Caso comum: global exato, globalgt, globallt, areacheck, true/false
assert vale("Global(\"chapter\",\"global\",5)", 5, "AR0100") == (True, set())
assert vale("GlobalGT(\"chapter\",\"global\",4)", 5, "AR0100") == (True, set())
assert vale("GlobalLT(\"chapter\",\"global\",6)", 5, "AR0100") == (True, set())
assert vale("AreaCheck(\"AR0100\")", 1, "AR0100") == (True, set())
assert vale("True()", 1, "AR0100") == (True, set())
assert vale("False()", 1, "AR0100") == (False, set())

# Limites: valor exato, um a menos, um a mais
assert vale("Global(\"chapter\",\"global\",5)", 5, "AR0100") == (True, set())
assert vale("Global(\"chapter\",\"global\",4)", 5, "AR0100") == (False, set())
assert vale("Global(\"chapter\",\"global\",6)", 5, "AR0100") == (False, set())
assert vale("GlobalGT(\"chapter\",\"global\",4)", 5, "AR0100") == (True, set())
assert vale("GlobalGT(\"chapter\",\"global\",5)", 5, "AR0100") == (False, set())
assert vale("GlobalGT(\"chapter\",\"global\",3)", 5, "AR0100") == (True, set())
assert vale("GlobalLT(\"chapter\",\"global\",6)", 5, "AR0100") == (True, set())
assert vale("GlobalLT(\"chapter\",\"global\",5)", 5, "AR0100") == (False, set())
assert vale("GlobalLT(\"chapter\",\"global\",7)", 5, "AR0100") == (True, set())

# SABIDOS: kickedout, idkickedout, bd_joined, ohh_hexxatjoined
assert vale("Global(\"kickedout\",\"locals\",0)", 1, "AR0100") == (True, set())
assert vale("Global(\"kickedout\",\"locals\",1)", 1, "AR0100") == (False, set())
assert vale("Global(\"idkickedout\",\"locals\",0)", 1, "AR0100") == (True, set())
assert vale("Global(\"bd_joined\",\"locals\",1)", 1, "AR0100") == (True, set())
assert vale("Global(\"bd_joined\",\"locals\",0)", 1, "AR0100") == (False, set())
assert vale("Global(\"ohh_hexxatjoined\",\"locals\",1)", 1, "AR0100") == (True, set())

# AreaCheck limites
assert vale("AreaCheck(\"AR0100\")", 1, "AR0100") == (True, set())
assert vale("AreaCheck(\"AR0200\")", 1, "AR0100") == (False, set())

# NOT (!) antes da condição
assert vale("!Global(\"chapter\",\"global\",5)", 5, "AR0100") == (False, set())
assert vale("!Global(\"chapter\",\"global\",4)", 5, "AR0100") == (True, set())
assert vale("!AreaCheck(\"AR0100\")", 1, "AR0100") == (False, set())
assert vale("!AreaCheck(\"AR0200\")", 1, "AR0100") == (True, set())

# OR(n) grupos
assert vale("OR(2) Global(\"chapter\",\"global\",5) Global(\"kickedout\",\"locals\",1)", 5, "AR0100") == (True, set())
assert vale("OR(2) Global(\"chapter\",\"global\",4) Global(\"kickedout\",\"locals\",1)", 5, "AR0100") == (False, set())
assert vale("OR(3) False() False() True()", 1, "AR0100") == (True, set())
assert vale("OR(2) False() False()", 1, "AR0100") == (False, set())

# Desconhecidas sem chute -> None no resultado, duvidas no set
r, d = vale("Global(\"unknown\",\"global\",1)", 1, "AR0100")
assert r is None
assert d == {"Global(\"unknown\",\"global\",1)"}

# Com chute preenche desconhecidas
r, d = vale("Global(\"unknown\",\"global\",1)", 1, "AR0100", chute={"Global(\"unknown\",\"global\",1)": True})
assert r is True
assert d == {"Global(\"unknown\",\"global\",1)"}

# NOT com desconhecida
r, d = vale("!Global(\"unknown\",\"global\",1)", 1, "AR0100")
assert r is None
assert d == {"Global(\"unknown\",\"global\",1)"}

# OR com misto conhecido/desconhecido
r, d = vale("OR(2) Global(\"chapter\",\"global\",5) Global(\"unknown\",\"global\",1)", 5, "AR0100")
assert r is True
assert d == {"Global(\"unknown\",\"global\",1)"}

# OR onde todos desconhecidos
r, d = vale("OR(2) Global(\"u1\",\"global\",1) Global(\"u2\",\"global\",1)", 1, "AR0100")
assert r is None
assert d == {"Global(\"u1\",\"global\",1)", "Global(\"u2\",\"global\",1)"}

# Gatilho vazio -> True (nenhum grupo falso)
assert vale("", 1, "AR0100") == (True, set())

# Múltiplas condições AND implícito (sem OR)
assert vale("Global(\"chapter\",\"global\",5) AreaCheck(\"AR0100\")", 5, "AR0100") == (True, set())
assert vale("Global(\"chapter\",\"global\",4) AreaCheck(\"AR0100\")", 5, "AR0100") == (False, set())

print("CERTO")
