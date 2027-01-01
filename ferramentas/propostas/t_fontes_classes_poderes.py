from funcao import poderes

# Caso comum: linhas válidas com AP_ e GA_, níveis dentro do limite (enumeração reinicia por linha)
assert poderes("h1\nh2\nh3\nx AP_FOO GA_BAR\nx AP_BAZ") == {"AP_FOO": [1], "GA_BAR": [2], "AP_BAZ": [1]}

# Texto vazio
assert poderes("") == {}

# None vira string vazia pelo (texto or "")
assert poderes(None) == {}

# Menos de 4 linhas: [3:] vazio
assert poderes("a\nb\nc") == {}

# Valor não começa com AP_ nem GA_ (ignora)
assert poderes("h1\nh2\nh3\nx XPTO\nx YYY") == {}

# Limite n <= 40: n=40 entra, n=41 não entra (por linha - cada linha tem 1 item, n=1 sempre)
# Para testar o limite, precisa de uma linha com muitos itens
linha_longa = "x " + " ".join(f"AP_L{i}" for i in range(1, 42))  # 40 itens: n=1..40
assert poderes(f"h1\nh2\nh3\n{linha_longa}") == {f"AP_L{i}": [i] for i in range(1, 41)}

# n=41 não entra (41º item da enumeração na mesma linha)
linha_longa41 = "x " + " ".join(f"AP_L{i}" for i in range(1, 43))  # 41 itens: n=1..41
assert poderes(f"h1\nh2\nh3\n{linha_longa41}") == {f"AP_L{i}": [i] for i in range(1, 41)}

# v[:3] exato "AP_" e "GA_" (case insensitive)
assert poderes("h1\nh2\nh3\nx ap_foo\nx ga_bar\nx Ap_Baz") == {"AP_FOO": [1], "GA_BAR": [1], "AP_BAZ": [1]}

# Valor com exatamente 3 chars "AP_" entra
assert poderes("h1\nh2\nh3\nx AP_\nx GA_") == {"AP_": [1], "GA_": [1]}

# Valor com 2 chars não entra (v[:3] pega o que tem, não bate)
assert poderes("h1\nh2\nh3\nx AP\nx GA") == {}

# Múltiplas ocorrências do mesmo poder na mesma linha: acumula
assert poderes("h1\nh2\nh3\nx AP_X AP_X AP_X") == {"AP_X": [1, 2, 3]}

# Múltiplas linhas com mesmo poder: acumula e ordena
assert poderes("h1\nh2\nh3\nx AP_X\nx AP_X\nx AP_X") == {"AP_X": [1, 1, 1]}

# Linhas extras após a 4ª: processa todas
assert poderes("h1\nh2\nh3\nx AP_A\nx AP_B\nx AP_C") == {"AP_A": [1], "AP_B": [1], "AP_C": [1]}

print("CERTO")
