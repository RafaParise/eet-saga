from funcao import de_espera

class MockLer:
    def __init__(self, dados):
        self.dados = dados
    def ler(self, tabela, formato):
        return self.dados.get(tabela)

# Caso comum: três tabelas com linhas válidas
dados_comuns = {
    "pdialog": b"header1\nheader2\nheader3\nA  B  C\nD  E* F\nG  H  I",
    "bgdialog": b"h1\nh2\nh3\nJ  K  L\nM  N  O",
    "25dialog": b"x\ny\nz\nP  Q  R",
}
m = MockLer(dados_comuns)
assert de_espera(m) == {"b", "h", "k", "n", "q"}

# Tabela vazia (None)
dados_vazio = {"pdialog": None, "bgdialog": b"", "25dialog": b"a\nb\nc"}
m = MockLer(dados_vazio)
assert de_espera(m) == set()

# Linha com exatamente 2 elementos (len == 2, não entra)
dados_dois = {"pdialog": b"h1\nh2\nh3\nA  B", "bgdialog": b"", "25dialog": b""}
m = MockLer(dados_dois)
assert de_espera(m) == set()

# Linha com exatamente 3 elementos (len == 3, entra)
dados_tres = {"pdialog": b"h1\nh2\nh3\nA  B  C", "bgdialog": b"", "25dialog": b""}
m = MockLer(dados_tres)
assert de_espera(m) == {"b"}

# Segundo elemento contém "*" (não entra)
dados_asterisco = {"pdialog": b"h1\nh2\nh3\nA  B*  C", "bgdialog": b"", "25dialog": b""}
m = MockLer(dados_asterisco)
assert de_espera(m) == set()

# Segundo elemento sem "*" (entra)
dados_sem_asterisco = {"pdialog": b"h1\nh2\nh3\nA  B  C", "bgdialog": b"", "25dialog": b""}
m = MockLer(dados_sem_asterisco)
assert de_espera(m) == {"b"}

# Múltiplas linhas na mesma tabela
dados_multi = {"pdialog": b"h1\nh2\nh3\nA  B  C\nD  E  F\nG  H* I", "bgdialog": b"", "25dialog": b""}
m = MockLer(dados_multi)
assert de_espera(m) == {"b", "e"}

# Minúsculas: função aplica .lower()
dados_case = {"pdialog": b"h1\nh2\nh3\nA  B  C", "bgdialog": b"", "25dialog": b""}
m = MockLer(dados_case)
assert de_espera(m) == {"b"}

# Tabela 25dialog também processada
dados_25 = {"pdialog": b"", "bgdialog": b"", "25dialog": b"h1\nh2\nh3\nX  Y  Z"}
m = MockLer(dados_25)
assert de_espera(m) == {"y"}

print("CERTO")
