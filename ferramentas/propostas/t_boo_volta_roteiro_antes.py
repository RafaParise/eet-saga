from funcao import roteiro_antes

# Caso comum: ActionOverride com ChangeAIScript antes do LeaveParty (deve passar)
assert roteiro_antes('ActionOverride("Jaheira",ChangeAIScript("",DEFAULT))\nActionOverride("Jaheira",LeaveParty())') == True

# Caso comum: LeaveParty direto com ChangeAIScript antes (deve passar)
assert roteiro_antes('\nChangeAIScript("",DEFAULT)\nLeaveParty()') == True

# Lista/texto vazio: sem LeaveParty (deve passar)
assert roteiro_antes('') == True
assert roteiro_antes('Outro texto qualquer') == True

# Limite: ChangeAIScript exatamente na posição do LeaveParty (não antes, deve falhar)
assert roteiro_antes('ActionOverride("Korgan",LeaveParty())\nChangeAIScript("",DEFAULT)') == False

# Limite: ChangeAIScript um caractere antes do LeaveParty (deve passar)
assert roteiro_antes('ActionOverride("Viconia",ChangeAIScript("",DEFAULT))ActionOverride("Viconia",LeaveParty())') == True

# Limite: ChangeAIScript um caractere depois do LeaveParty (deve falhar)
assert roteiro_antes('ActionOverride("Edwin",LeaveParty())XChangeAIScript("",DEFAULT)') == False

# If principal: sai existe, tira não existe antes (deve falhar)
assert roteiro_antes('ActionOverride("Minsc",LeaveParty())') == False

# If principal: sai existe, tira existe depois (deve falhar)
assert roteiro_antes('ActionOverride("Aerie",LeaveParty())\nChangeAIScript("",DEFAULT)') == False

# If interno (linha 10): quem existe e tem ChangeAIScript próprio antes do sai (continue, não falha)
assert roteiro_antes('ActionOverride("HaerDalis",ChangeAIScript("",DEFAULT))\nActionOverride("HaerDalis",LeaveParty())') == True

# If interno: quem existe mas ChangeAIScript é de outro (não continua, falha)
assert roteiro_antes('ActionOverride("Cernd",ChangeAIScript("",DEFAULT))\nActionOverride("Valygar",LeaveParty())') == False

# Múltiplos ActionOverride: um passa, outro falha (deve falhar no primeiro que falhar)
assert roteiro_antes('ActionOverride("Keldorn",ChangeAIScript("",DEFAULT))\nActionOverride("Keldorn",LeaveParty())\nActionOverride("Anomen",LeaveParty())') == False

# LeaveParty direto (quem=None) com ChangeAIScript antes (deve passar)
assert roteiro_antes('\nChangeAIScript("",DEFAULT)\nLeaveParty()') == True

# LeaveParty direto sem ChangeAIScript (deve falhar)
assert roteiro_antes('\nLeaveParty()') == False

# ChangeAIScript com espaços diferentes (não casa com o padrão exato, deve falhar)
assert roteiro_antes('ActionOverride("Yoshimo",ChangeAIScript( "",DEFAULT ))\nActionOverride("Yoshimo",LeaveParty())') == False

print("CERTO")
