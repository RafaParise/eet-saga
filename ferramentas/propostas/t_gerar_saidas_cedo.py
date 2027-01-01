from funcao import cedo

# Caso comum: conserto com quem, LeaveParty achado, script nao presente -> insere antes
acoes = 'ActionOverride("Minsc",LeaveParty())\n'
consertos = [{"depois": 'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))'}]
assert cedo(acoes, consertos) == 'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))\nActionOverride("Minsc",LeaveParty())\n'

# Lista vazia de consertos -> retorna acoes inalterado
assert cedo("qualquer coisa", []) == "qualquer coisa"

# Texto vazio de acoes -> retorna vazio
assert cedo("", [{"depois": 'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))'}]) == ""

# Conserto sem ActionOverride no depois (quem=None) -> busca LeaveParty() simples
acoes = 'LeaveParty()\n'
consertos = [{"depois": 'ChangeAIScript("",DEFAULT)'}]
assert cedo(acoes, consertos) == 'ChangeAIScript("",DEFAULT)\nLeaveParty()\n'

# Script ja presente antes do LeaveParty -> nao insere de novo
acoes = 'ChangeAIScript("",DEFAULT)\nLeaveParty()\n'
consertos = [{"depois": 'ChangeAIScript("",DEFAULT)'}]
assert cedo(acoes, consertos) == 'ChangeAIScript("",DEFAULT)\nLeaveParty()\n'

# LeaveParty nao encontrado -> nao insere
acoes = 'OutraAcao()\n'
consertos = [{"depois": 'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))'}]
assert cedo(acoes, consertos) == 'OutraAcao()\n'

# Multiplos consertos -> cada um tratado
acoes = 'ActionOverride("Minsc",LeaveParty())\nActionOverride("Jaheira",LeaveParty())\n'
consertos = [
    {"depois": 'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))'},
    {"depois": 'ActionOverride("Jaheira",ChangeAIScript("",DEFAULT))'},
]
esperado = (
    'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))\n'
    'ActionOverride("Minsc",LeaveParty())\n'
    'ActionOverride("Jaheira",ChangeAIScript("",DEFAULT))\n'
    'ActionOverride("Jaheira",LeaveParty())\n'
)
assert cedo(acoes, consertos) == esperado

# Case insensitive: regex usa re.I
acoes = 'actionoverride("Minsc",leaveparty())\n'
consertos = [{"depois": 'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))'}]
assert cedo(acoes, consertos) == 'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))\nactionoverride("Minsc",leaveparty())\n'

# Whitespace antes do LeaveParty -> regex (?m)^[ \t]* pega; insere no inicio do match (antes do whitespace)
acoes = '  ActionOverride("Minsc",LeaveParty())\n'
consertos = [{"depois": 'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))'}]
assert cedo(acoes, consertos) == 'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))\n  ActionOverride("Minsc",LeaveParty())\n'

# Conserto com quem mas acoes tem LeaveParty simples (sem ActionOverride) -> nao casa, nao insere
acoes = 'LeaveParty()\n'
consertos = [{"depois": 'ActionOverride("Minsc",ChangeAIScript("",DEFAULT))'}]
assert cedo(acoes, consertos) == 'LeaveParty()\n'

# Conserto sem quem mas acoes tem ActionOverride -> nao casa, nao insere
acoes = 'ActionOverride("Minsc",LeaveParty())\n'
consertos = [{"depois": 'ChangeAIScript("",DEFAULT)'}]
assert cedo(acoes, consertos) == 'ActionOverride("Minsc",LeaveParty())\n'

# Limite: script presente mas DEPOIS do LeaveParty -> insere antes (nao conta como "ja presente")
acoes = 'LeaveParty()\nChangeAIScript("",DEFAULT)\n'
consertos = [{"depois": 'ChangeAIScript("",DEFAULT)'}]
assert cedo(acoes, consertos) == 'ChangeAIScript("",DEFAULT)\nLeaveParty()\nChangeAIScript("",DEFAULT)\n'

# Conserto com depois vazio -> outro_de retorna None -> busca LeaveParty simples
acoes = 'LeaveParty()\n'
consertos = [{"depois": ""}]
assert cedo(acoes, consertos) == 'ChangeAIScript("",DEFAULT)\nLeaveParty()\n'

# Conserto com depois que nao casa regex -> outro_de retorna None
acoes = 'LeaveParty()\n'
consertos = [{"depois": 'OutraCoisa()'}]
assert cedo(acoes, consertos) == 'ChangeAIScript("",DEFAULT)\nLeaveParty()\n'

print("CERTO")
