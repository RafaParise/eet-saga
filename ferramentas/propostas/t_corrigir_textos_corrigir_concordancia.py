from funcao import corrigir_concordancia

# caso comum: artigo errado + palavra -> artigo certo
entradas = [(b"h1", b"um arma")]
pares = [("um", "arma", "uma")]
out, feitas = corrigir_concordancia(entradas, pares)
assert out == [(b"h1", b"uma arma")]
assert feitas == [(0, "um arma", "uma arma")]

# maiuscula no comeco da frase
entradas = [(b"h1", b"Um arma")]
pares = [("um", "arma", "uma")]
out, feitas = corrigir_concordancia(entradas, pares)
assert out == [(b"h1", b"Uma arma")]
assert feitas == [(0, "Um arma", "Uma arma")]

# palavra nao esta nos pares -> nao troca (if not b)
entradas = [(b"h1", b"um livro")]
pares = [("um", "arma", "uma")]
out, feitas = corrigir_concordancia(entradas, pares)
assert out == [(b"h1", b"um livro")]
assert feitas == []

# fronteira de palavra: "um armazem" nao toca
entradas = [(b"h1", b"um armazem")]
pares = [("um", "arma", "uma")]
out, feitas = corrigir_concordancia(entradas, pares)
assert out == [(b"h1", b"um armazem")]
assert feitas == []

# multiplas ocorrencias no mesmo texto
entradas = [(b"h1", b"um arma e um arma")]
pares = [("um", "arma", "uma")]
out, feitas = corrigir_concordancia(entradas, pares)
assert out == [(b"h1", b"uma arma e uma arma")]
assert len(feitas) == 2

# lista de entradas vazia
entradas = []
pares = [("um", "arma", "uma")]
out, feitas = corrigir_concordancia(entradas, pares)
assert out == []
assert feitas == []

# texto vazio (bytes vazios)
entradas = [(b"h1", b"")]
pares = [("um", "arma", "uma")]
out, feitas = corrigir_concordancia(entradas, pares)
assert out == [(b"h1", b"")]
assert feitas == []

# pares vazio -> regex vazio, nada casa
entradas = [(b"h1", b"um arma")]
pares = []
out, feitas = corrigir_concordancia(entradas, pares)
assert out == [(b"h1", b"um arma")]
assert feitas == []

# artigo ja certo -> nao muda (novo == texto)
entradas = [(b"h1", b"uma arma")]
pares = [("um", "arma", "uma")]
out, feitas = corrigir_concordancia(entradas, pares)
assert out == [(b"h1", b"uma arma")]
assert feitas == []

# multiplo cabecalho, so o segundo casa
entradas = [(b"h1", b"um livro"), (b"h2", b"um arma")]
pares = [("um", "arma", "uma")]
out, feitas = corrigir_concordancia(entradas, pares)
assert out == [(b"h1", b"um livro"), (b"h2", b"uma arma")]
assert feitas == [(1, "um arma", "uma arma")]

# palavra com hifen na fronteira (regex usa [\w-])
entradas = [(b"h1", b"um arma-de-fogo")]
pares = [("um", "arma", "uma")]
out, feitas = corrigir_concordancia(entradas, pares)
assert out == [(b"h1", b"um arma-de-fogo")]
assert feitas == []

print("CERTO")
