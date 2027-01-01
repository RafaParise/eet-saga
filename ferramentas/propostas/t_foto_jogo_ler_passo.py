from funcao import ler_passo

# Casos comuns
assert ler_passo("espera:1.5") == ("espera", 1.5)
assert ler_passo("tecla:a") == ("tecla", "a")
assert ler_passo("clique:100,200") == ("clique", (100, 200))
assert ler_passo("direito:50,60") == ("direito", (50, 60))
assert ler_passo("desce:10,20") == ("desce", (10, 20))
assert ler_passo("aponta:30,40") == ("aponta", (30, 40))
assert ler_passo("texto:hello") == ("texto", "hello")
assert ler_passo("foto:arquivo.png") == ("foto", "arquivo.png")
assert ler_passo("ponteiro:algo") == ("ponteiro", "algo")
assert ler_passo("console:cmd") == ("console", "cmd")
assert ler_passo("chama:funcao") == ("chama", "funcao")
assert ler_passo("heroi:1") == ("heroi", 1)
assert ler_passo("equipe:2") == ("equipe", 2)
assert ler_passo("saves:algo") == ("saves", "algo")
assert ler_passo("grava:algo") == ("grava", "algo")
assert ler_passo("log:algo") == ("log", "algo")
assert ler_passo("pula:algo") == ("pula", "algo")

# clique/direito com botao por nome (formato nome/botao)
assert ler_passo("clique:botao/nome") == ("clique", "botao/nome")
assert ler_passo("direito:outro/botao") == ("direito", "outro/botao")

# Limites de int (heroi, equipe, coordenadas)
assert ler_passo("heroi:0") == ("heroi", 0)
assert ler_passo("heroi:-1") == ("heroi", -1)
assert ler_passo("heroi:999999") == ("heroi", 999999)
assert ler_passo("equipe:0") == ("equipe", 0)
assert ler_passo("clique:0,0") == ("clique", (0, 0))
assert ler_passo("clique:-1,-1") == ("clique", (-1, -1))

# Limites de float (espera)
assert ler_passo("espera:0.0") == ("espera", 0.0)
assert ler_passo("espera:-0.1") == ("espera", -0.1)
assert ler_passo("espera:0.1") == ("espera", 0.1)

# Erros: tipo invalido
try:
    ler_passo("invalido:valor")
    assert False, "deveria falhar"
except SystemExit:
    pass

# Erros: valor vazio
try:
    ler_passo("espera:")
    assert False, "deveria falhar"
except SystemExit:
    pass

# Erros: string vazia
try:
    ler_passo("")
    assert False, "deveria falhar"
except SystemExit:
    pass

# Erros: heroi nao inteiro
try:
    ler_passo("heroi:abc")
    assert False, "deveria falhar"
except ValueError:
    pass

# Erros: espera nao float
try:
    ler_passo("espera:abc")
    assert False, "deveria falhar"
except ValueError:
    pass

# Erros: clique coordenadas malformadas (falta virgula)
try:
    ler_passo("clique:100")
    assert False, "deveria falhar"
except ValueError:
    pass

# Erros: clique coordenadas malformadas (tres partes)
try:
    ler_passo("clique:1,2,3")
    assert False, "deveria falhar"
except ValueError:
    pass

print("CERTO")
