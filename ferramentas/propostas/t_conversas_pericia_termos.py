from funcao import termos

# caso comum: chamadas simples sem parênteses aninhados
assert termos("MoveToPoint([100,200])") == [["MoveToPoint([100,200])"]]
assert termos("Action(1)") == [["Action(1)"]]
assert termos("Global(\"Var\",\"GLOBAL\",1)") == [["Global(\"Var\",\"GLOBAL\",1)"]]

# lista vazia / texto vazio
assert termos("") == []
assert termos("   ") == []
assert termos("sem chamadas aqui") == []

# OR(0) - limite exato: pega só o próprio OR
assert termos("OR(0)") == [["OR(0)"]]

# OR(1) - limite exato: pega OR + 1 seguinte
assert termos("OR(1)\nAction(1)") == [["OR(1)", "Action(1)"]]

# OR(2) - limite exato: pega OR + 2 seguintes
assert termos("OR(2)\nAction(1)\nAction(2)") == [["OR(2)", "Action(1)", "Action(2)"]]

# OR(1) com um a menos (só OR, sem seguinte) - pega o que tem
assert termos("OR(1)") == [["OR(1)"]]

# OR(2) com um a mais (3 seguintes) - pega só 2 seguintes, o resto vira novo grupo
assert termos("OR(2)\nAction(1)\nAction(2)\nAction(3)") == [["OR(2)", "Action(1)", "Action(2)"], ["Action(3)"]]

# NextTriggerObject vai junto da seguinte
assert termos("NextTriggerObject(LastSeenBy)\nAction(1)") == [["NextTriggerObject(LastSeenBy)\nAction(1)"]]

# NextTriggerObject sozinho no fim - fica em junto mas não tem seguinte, some
assert termos("NextTriggerObject(LastSeenBy)") == []

# múltiplos ORs seguidos - cada OR pega seus seguintes
assert termos("OR(1)\nAction(1)\nOR(1)\nAction(2)") == [["OR(1)", "Action(1)"], ["OR(1)", "Action(2)"]]

# OR com NextTriggerObject antes - o NextTriggerObject gruda no OR, mas o OR não pega o seguinte (já foi consumido)
assert termos("NextTriggerObject(X)\nOR(1)\nAction(1)") == [["NextTriggerObject(X)\nOR(1)"], ["Action(1)"]]

# chamada com ! no início
assert termos("!Global(\"Var\",\"GLOBAL\",1)") == [["!Global(\"Var\",\"GLOBAL\",1)"]]

# chamada com aspas e parênteses aninhados: só a interna é capturada
assert termos('ActionOverride("Player 1",MoveToPoint([100,200]))') == [["MoveToPoint([100,200])"]]

# \0 é removido antes do findall
assert termos("Action(1)\0Action(2)") == [["Action(1)"], ["Action(2)"]]

# chamadas com parênteses aninhados: só a interna é capturada
assert termos("ActionOverride(Player1,MoveToPoint([100,200]))") == [["MoveToPoint([100,200])"]]

# OR case-insensitive
assert termos("or(1)\nAction(1)") == [["or(1)", "Action(1)"]]

print("CERTO")
