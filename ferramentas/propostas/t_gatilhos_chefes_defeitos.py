from funcao import defeitos

# Caso comum: gatilho com morte válida e faz com cena válida
gat = [{"roteiro": "R1", "mortes": ["inimigo1"], "faz": [("startcutscene", "cena1")]}]
cria = {"inimigo1"}
fichas = {"inimigo1": {"inimigo1"}}
areas = set()
letreiro = set()
cenas = {"cena1"}
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == []

# Lista vazia de gatilhos
assert defeitos([], set(), {}, set(), set(), set()) == []

# Morte em letreiro: deve pular
gat = [{"roteiro": "R1", "mortes": ["!inimigo1"], "faz": []}]
cria = set()
fichas = {"inimigo1": {"inimigo1"}}
areas = set()
letreiro = {"inimigo1"}
cenas = set()
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == []

# Morte é PROPRIO: deve pular
gat = [{"roteiro": "R1", "mortes": ["(ele mesmo)"], "faz": []}]
cria = set()
fichas = {}
areas = set()
letreiro = set()
cenas = set()
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == []

# Morte não está em fichas: NINGUEM
gat = [{"roteiro": "R1", "mortes": ["fantasma"], "faz": []}]
cria = set()
fichas = {}
areas = set()
letreiro = set()
cenas = set()
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == [("NINGUEM", "R1", "fantasma")]

# Morte em fichas mas sem lugar (nem em cria nem em areas): SEM LUGAR
gat = [{"roteiro": "R1", "mortes": ["inimigo1"], "faz": []}]
cria = set()
fichas = {"inimigo1": {"inimigo1"}}
areas = set()
letreiro = set()
cenas = set()
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == [("SEM LUGAR", "R1", "inimigo1")]

# Morte em fichas e em cria: não adiciona SEM LUGAR
gat = [{"roteiro": "R1", "mortes": ["inimigo1"], "faz": []}]
cria = {"inimigo1"}
fichas = {"inimigo1": {"inimigo1"}}
areas = set()
letreiro = set()
cenas = set()
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == []

# Morte em fichas e em areas: não adiciona SEM LUGAR
gat = [{"roteiro": "R1", "mortes": ["inimigo1"], "faz": []}]
cria = set()
fichas = {"inimigo1": {"inimigo1"}}
areas = {"inimigo1"}
letreiro = set()
cenas = set()
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == []

# Faz com cena em CENA e alvo não em cenas: SEM CENA
gat = [{"roteiro": "R1", "mortes": [], "faz": [("startcutscene", "cena_inexistente")]}]
cria = set()
fichas = {}
areas = set()
letreiro = set()
cenas = {"cena1"}
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == [("SEM CENA", "R1", "cena_inexistente")]

# Faz com cena em CENA e alvo em cenas: não adiciona
gat = [{"roteiro": "R1", "mortes": [], "faz": [("startcutscene", "cena1")]}]
cria = set()
fichas = {}
areas = set()
letreiro = set()
cenas = {"cena1"}
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == []

# Faz com cena não em CENA: não adiciona
gat = [{"roteiro": "R1", "mortes": [], "faz": [("outra_acao", "alvo")]}]
cria = set()
fichas = {}
areas = set()
letreiro = set()
cenas = set()
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == []

# Faz com alvo vazio: não adiciona (alvo falsy)
gat = [{"roteiro": "R1", "mortes": [], "faz": [("startcutscene", "")]}]
cria = set()
fichas = {}
areas = set()
letreiro = set()
cenas = set()
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == []

# Múltiplos gatilhos: ordenação do resultado
gat = [
    {"roteiro": "R2", "mortes": ["a"], "faz": []},
    {"roteiro": "R1", "mortes": ["b"], "faz": []},
]
cria = set()
fichas = {}
areas = set()
letreiro = set()
cenas = set()
resultado = defeitos(gat, cria, fichas, areas, letreiro, cenas)
assert resultado == [("NINGUEM", "R1", "b"), ("NINGUEM", "R2", "a")]

# Limite: string vazia em mortes (não em letreiro, não em fichas)
gat = [{"roteiro": "R1", "mortes": [""], "faz": []}]
cria = set()
fichas = {}
areas = set()
letreiro = set()
cenas = set()
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == [("NINGUEM", "R1", "")]

# Limite: string vazia em letreiro (morte "" pula por estar em letreiro)
gat = [{"roteiro": "R1", "mortes": [""], "faz": []}]
cria = set()
fichas = {}
areas = set()
letreiro = {""}
cenas = set()
assert defeitos(gat, cria, fichas, areas, letreiro, cenas) == []

print("CERTO")
