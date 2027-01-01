from funcao import juntar

# Caso comum: vários títulos, alguns com mesmo título limpo e elementos diferentes
linhas = [
    (1, "fogo", "dano", "a", "Bola de Fogo"),
    (2, "gelo", "escola", "b", "Bola de Fogo"),
    (3, "fogo", "nome", "c", "Bola de Fogo (lançado anteriormente)"),
]
# fogo vence (tipo dano=3, freq=2); linha 1 e 3 têm elemento fogo -> ficam; linha 2 muda
assert juntar(linhas) == [
    (1, "fogo", "dano", "a", "Bola de Fogo"),
    (2, "fogo", "igual a 1", "b", "Bola de Fogo"),
    (3, "fogo", "nome", "c", "Bola de Fogo (lançado anteriormente)"),
]

# Lista vazia
assert juntar([]) == []

# Título vazio após limpo (só "(lançado anteriormente)") -> if limpo(...) é False, não agrupa, retorna original
linhas_vazio = [
    (1, "fogo", "dano", "a", "(lançado anteriormente)"),
    (2, "gelo", "escola", "b", "(lançado anteriormente)"),
]
assert juntar(linhas_vazio) == [
    (1, "fogo", "dano", "a", "(lançado anteriormente)"),
    (2, "gelo", "escola", "b", "(lançado anteriormente)"),
]

# Um só elemento no grupo: não entra no if len > 1, retorna original
linhas_solo = [
    (1, "fogo", "dano", "a", "Chama"),
]
assert juntar(linhas_solo) == [(1, "fogo", "dano", "a", "Chama")]

# Dois elementos, mesmo tipo "dano": desempate por frequência (n[x[1]]) e depois x[0]
linhas_freq = [
    (10, "fogo", "dano", "a", "Explosão"),
    (20, "gelo", "dano", "b", "Explosão"),
    (30, "fogo", "dano", "c", "Explosão"),
]
# fogo aparece 2x, gelo 1x -> fogo vence; max pega o maior x[0] entre fogos (30)
# linhas com elemento fogo não mudam; gelo muda para "igual a 30"
assert juntar(linhas_freq) == [
    (10, "fogo", "dano", "a", "Explosão"),
    (20, "fogo", "igual a 30", "b", "Explosão"),
    (30, "fogo", "dano", "c", "Explosão"),
]

# Empate na frequência: vence o maior x[0]
linhas_empate_id = [
    (5, "fogo", "dano", "a", "Raio"),
    (15, "gelo", "dano", "b", "Raio"),
]
# gelo tem x[0]=15 > 5 -> gelo vence; linha 1 muda, linha 2 já é gelo
assert juntar(linhas_empate_id) == [
    (5, "gelo", "igual a 15", "a", "Raio"),
    (15, "gelo", "dano", "b", "Raio"),
]

# Prioridade de tipo: "dano" (3) > não escola/nome (2) > "nome" (1) > "escola" (0)
linhas_tipo = [
    (1, "fogo", "escola", "a", "Magia"),
    (2, "gelo", "nome", "b", "Magia"),
    (3, "ar", "outro", "c", "Magia"),
    (4, "terra", "dano", "d", "Magia"),
]
# terra (dano=3) vence; linha 4 já é terra -> não muda
assert juntar(linhas_tipo) == [
    (1, "terra", "igual a 4", "a", "Magia"),
    (2, "terra", "igual a 4", "b", "Magia"),
    (3, "terra", "igual a 4", "c", "Magia"),
    (4, "terra", "dano", "d", "Magia"),
]

# Limite: "dano" em x[2] dá 3 pontos; sem "dano" e não escola/nome dá 2
linhas_limite_dano = [
    (1, "fogo", "dano_fogo", "a", "Teste"),  # contém "dano" -> 3
    (2, "gelo", "dano", "b", "Teste"),       # contém "dano" -> 3
    (3, "ar", "cura", "c", "Teste"),         # não escola/nome -> 2
]
# fogo e gelo empatam no tipo (3), fogo tem x[0]=1, gelo x[0]=2 -> gelo vence
# linha 2 já é gelo -> não muda
assert juntar(linhas_limite_dano) == [
    (1, "gelo", "igual a 2", "a", "Teste"),
    (2, "gelo", "dano", "b", "Teste"),
    (3, "gelo", "igual a 2", "c", "Teste"),
]

# Limite: "nome" dá 1 ponto; "escola" dá 0
linhas_limite_nome = [
    (1, "fogo", "nome", "a", "Teste2"),
    (2, "gelo", "escola", "b", "Teste2"),
]
# fogo (nome=1) vence gelo (escola=0); linha 1 já é fogo -> não muda
assert juntar(linhas_limite_nome) == [
    (1, "fogo", "nome", "a", "Teste2"),
    (2, "fogo", "igual a 1", "b", "Teste2"),
]

# Título com "(lançado anteriormente)" no meio -> limpo deixa espaço duplo, títulos diferentes -> grupos separados
linhas_meio = [
    (1, "fogo", "dano", "a", "Feitiço (lançado anteriormente) Extra"),
    (2, "gelo", "escola", "b", "Feitiço Extra"),
]
assert juntar(linhas_meio) == [
    (1, "fogo", "dano", "a", "Feitiço (lançado anteriormente) Extra"),
    (2, "gelo", "escola", "b", "Feitiço Extra"),
]

# Elemento já igual ao melhor: não muda (m[1] != x[1] é False)
linhas_mesmo = [
    (1, "fogo", "dano", "a", "Igual"),
    (2, "fogo", "escola", "b", "Igual"),
]
# ambos têm elemento "fogo" -> m[1] == x[1] para ambos -> nenhum muda
assert juntar(linhas_mesmo) == [
    (1, "fogo", "dano", "a", "Igual"),
    (2, "fogo", "escola", "b", "Igual"),
]

print("CERTO")
