from funcao import suspeita

# Caso comum: ActionOverride do dono COM LeaveParty, mas SEM outro ActionOverride antes E SEM LeaveParty direto -> None
assert suspeita(['ActionOverride("Player1",LeaveParty())'], {"player1"}) is None

# Lista vazia
assert suspeita([], {"player1"}) is None

# Donos vazio
assert suspeita(['ActionOverride("Player1",LeaveParty())'], set()) is None

# ActionOverride do dono, sem LeaveParty
assert suspeita(['ActionOverride("Player1",MoveToPoint([100,200]))'], {"player1"}) is None

# Múltiplos ActionOverride antes do LeaveParty, um com changeaiscript -> "antes" com o changeaiscript
assert suspeita([
    'ActionOverride("Player1",ChangeAIScript("foo",CLASS))',
    'ActionOverride("Player1",LeaveParty())',
], {"player1"}) == ("antes", 'ActionOverride("Player1",ChangeAIScript("foo",CLASS))', ['ActionOverride("Player1",LeaveParty())'])

# Múltiplos ActionOverride antes do LeaveParty, nenhum com changeaiscript -> "antes" com o primeiro
assert suspeita([
    'ActionOverride("Player1",MoveToPoint([100,200]))',
    'ActionOverride("Player1",LeaveParty())',
], {"player1"}) == ("antes", 'ActionOverride("Player1",MoveToPoint([100,200]))', ['ActionOverride("Player1",LeaveParty())'])

# Três ActionOverride: primeiro sem, segundo com changeai, terceiro com LP -> "antes" com o changeai
assert suspeita([
    'ActionOverride("Player1",MoveToPoint())',
    'ActionOverride("Player1",ChangeAIScript("foo",CLASS))',
    'ActionOverride("Player1",LeaveParty())',
], {"player1"}) == ("antes", 'ActionOverride("Player1",ChangeAIScript("foo",CLASS))', ['ActionOverride("Player1",LeaveParty())'])

# ActionOverride do dono COM LeaveParty + Direct LeaveParty, SEM ActionOverride antes -> "duas"
assert suspeita([
    'ActionOverride("Player1",LeaveParty())',
    'LeaveParty()',
], {"player1"}) == ("duas", 'LeaveParty()', ['ActionOverride("Player1",LeaveParty())', 'LeaveParty()'])

# Direct LeaveParty antes do ActionOverride do dono COM LeaveParty, SEM ActionOverride antes -> "duas"
assert suspeita([
    'LeaveParty()',
    'ActionOverride("Player1",LeaveParty())',
], {"player1"}) == ("duas", 'LeaveParty()', ['LeaveParty()', 'ActionOverride("Player1",LeaveParty())'])

# ActionOverride do dono SEM LeaveParty + Direct LeaveParty -> None (sai is None)
assert suspeita([
    'ActionOverride("Player1",MoveToPoint())',
    'LeaveParty()',
], {"player1"}) is None

# ActionOverride do dono COM LeaveParty, outro AO antes, Direct depois -> "antes" (antes existe)
assert suspeita([
    'ActionOverride("Player1",MoveToPoint())',
    'ActionOverride("Player1",LeaveParty())',
    'LeaveParty()',
], {"player1"}) == ("antes", 'ActionOverride("Player1",MoveToPoint())', ['ActionOverride("Player1",LeaveParty())', 'LeaveParty()'])

# Case insensitive: owner com maiúsculas, donos minúsculo
assert suspeita(['ActionOverride("PLAYER1",LeaveParty())'], {"player1"}) is None

# Case insensitive: ActionOverride e LeaveParty com maiúsculas
assert suspeita(['actionoverride("Player1",leaveparty())'], {"player1"}) is None

# Owner com espaços na linha, donos sem espaços (replace remove espaços)
assert suspeita(['ActionOverride("Player 1",LeaveParty())'], {"player1"}) is None

# Owner com espaços no donos, linha sem espaços -> não casa
assert suspeita(['ActionOverride("Player1",LeaveParty())'], {"player 1"}) is None

# Dois donos, apenas um tem ActionOverride com LeaveParty, sem antes -> None
assert suspeita(['ActionOverride("Player2",LeaveParty())'], {"player1", "player2"}) is None

# Dois donos, Player1 tem AO antes do AO LeaveParty do Player2
assert suspeita([
    'ActionOverride("Player1",MoveToPoint())',
    'ActionOverride("Player2",LeaveParty())',
], {"player1", "player2"}) == ("antes", 'ActionOverride("Player1",MoveToPoint())', ['ActionOverride("Player2",LeaveParty())'])

# changeaiscript em minúscula
assert suspeita([
    'ActionOverride("Player1",changeaiscript("foo",CLASS))',
    'ActionOverride("Player1",LeaveParty())',
], {"player1"}) == ("antes", 'ActionOverride("Player1",changeaiscript("foo",CLASS))', ['ActionOverride("Player1",LeaveParty())'])

# ActionOverride de outro dono COM LeaveParty + Direct LeaveParty -> None (sem AO do dono com LP)
assert suspeita([
    'ActionOverride("Player2",LeaveParty())',
    'LeaveParty()',
], {"player1"}) is None

# Apenas LeaveParty direto duplicado -> None (sem AO do dono com LP)
assert suspeita(['LeaveParty()', 'LeaveParty()'], {"player1"}) is None

# ActionOverride do dono COM LeaveParty, outro dono tem AO antes -> "antes" com o do outro dono
assert suspeita([
    'ActionOverride("Player2",MoveToPoint())',
    'ActionOverride("Player1",LeaveParty())',
], {"player1", "player2"}) == ("antes", 'ActionOverride("Player2",MoveToPoint())', ['ActionOverride("Player1",LeaveParty())'])

# ActionOverride do dono COM LeaveParty, outro dono tem AO com changeai antes -> "antes" com o changeai
assert suspeita([
    'ActionOverride("Player2",ChangeAIScript("foo",CLASS))',
    'ActionOverride("Player1",LeaveParty())',
], {"player1", "player2"}) == ("antes", 'ActionOverride("Player2",ChangeAIScript("foo",CLASS))', ['ActionOverride("Player1",LeaveParty())'])

print("CERTO")
